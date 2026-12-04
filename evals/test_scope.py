#!/usr/bin/env python3
"""Deterministic checks for modes: profile, vision, action and reach. Run: python evals/test_scope.py

A small shared repository is built in a temporary folder: two teams, one developer ("me") whose
recent commits and uncommitted work are the touched files, and a colleague. Scripts are run as the
orchestrator runs them. No model, no network.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "skills" / "serpette-run" / "scripts"
ME, COLLEAGUE = "me@example.com", "colleague@example.com"
HELPER = "def {name}(rows):\n    total = 0\n    for row in rows:\n        if row.amount > 0:\n            total += row.amount * row.rate\n    return round(total, 2)\n"
OWNERS = "*            @org/everyone\n/payments/   @org/payments\n/orders/     @org/orders\n/payments/shared_rates.py @org/orders\n"


class Base(unittest.TestCase):
    config = ""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "repo"
        self.repo.mkdir()
        self.env = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_SYSTEM": os.devnull}
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", ME)
        self.git("config", "user.name", "Me")
        self.write(".git/info/exclude", ".serpette/\n")
        old = "2020-01-01T12:00:00"
        # the colleague's code, and a file of mine from long ago
        self.commit({"orders/totals.py": HELPER.format(name="order_total"), "orders/api.py": "def api():\n    return 1\n",
                     "payments/legacy.py": "def legacy():\n    return 0\n", "payments/shared_rates.py": "RATES = {}\n",
                     "CODEOWNERS": OWNERS, "docs/notes.md": "notes\n"}, COLLEAGUE, old)
        # two files that change together, twice
        for n in (1, 2):
            self.commit({"payments/refund.py": f"def refund():\n    return {n}\n", "orders/ledger.py": f"LEDGER = {n}\n"}, COLLEAGUE, old)
        # my recent work: a near-copy of the colleague's helper, and the refund file
        self.commit({"payments/totals.py": HELPER.format(name="payment_total"), "payments/refund.py": "def refund():\n    return 3\n"}, ME)
        self.write("payments/draft.py", "def draft():\n    return 1\n")
        self.git("add", "payments/draft.py")  # uncommitted work counts as touched
        if self.config:
            self.write(".serpette/config.yaml", self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, path, text):
        (self.repo / path).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / path).write_text(text)

    def git(self, *args, env=None):
        done = subprocess.run(["git", *args], cwd=self.repo, env=env or self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return done.stdout.strip()

    def commit(self, files, email, date=None):
        for path, text in files.items():
            self.write(path, text)
        env = {**self.env, "GIT_AUTHOR_EMAIL": email, "GIT_COMMITTER_EMAIL": email, "GIT_AUTHOR_NAME": email.split("@")[0],
               "GIT_COMMITTER_NAME": email.split("@")[0], **({"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date} if date else {})}
        self.git("add", *files, env=env)
        self.git("commit", "-q", "-m", "work", "--", *files, env=env)

    def run_script(self, script, *args, code=0):
        done = subprocess.run([sys.executable, str(SCRIPTS / script), *args], cwd=self.repo, env=self.env, capture_output=True, text=True)
        self.assertEqual(done.returncode, code, done.stderr + done.stdout)
        self.stderr = done.stderr
        return json.loads(done.stdout) if done.stdout.strip().startswith("{") else done.stdout.strip() or done.stderr.strip()

    def branch(self, name, path):
        self.git("checkout", "-q", "-b", name)
        self.commit({path: "# changed\n"}, ME)
        self.git("checkout", "-q", "main")


class Mine(Base):
    """The default: what I touched and what sits next to it, read; only what I touched, changed."""

    def test_default_profile_is_mine(self):
        out = self.run_script("scope.py")
        self.assertEqual((out["profile"], out["vision"], out["action"], out["platform"]), ("mine", "touched", "safe", "local"))

    def test_touched_is_my_recent_commits_and_my_uncommitted_work(self):
        out = self.run_script("scope.py")
        self.assertEqual(out["touched"], ["payments/draft.py", "payments/refund.py", "payments/totals.py"])
        self.assertNotIn("payments/legacy.py", out["vision_files"], "nobody touched it lately and nothing ties it to my work")

    def test_neighbours_are_read_and_not_changed(self):
        out = self.run_script("scope.py")
        self.assertEqual(out["neighbours"], ["orders/totals.py", "orders/ledger.py"], "the near-copy first, then the file that changes with mine")
        self.assertEqual(out["vision_files"], sorted(out["touched"] + out["neighbours"]))
        self.assertEqual(out["reach_files"], out["touched"])

    def test_neighbours_are_capped(self):
        self.write(".serpette/config.yaml", "max_neighbours: 1\n")
        self.assertEqual(self.run_script("scope.py")["neighbours"], ["orders/totals.py"])

    def test_how_far_back_recent_goes_is_a_setting(self):
        self.write(".serpette/config.yaml", "touched_days: 5000\n")
        self.assertNotIn("orders/api.py", self.run_script("scope.py")["touched"])
        self.git("config", "user.email", COLLEAGUE)
        self.assertIn("orders/api.py", self.run_script("scope.py")["touched"])

    def test_a_branch_that_leaves_the_reach_is_refused(self):
        self.branch("serpette/1-mine", "payments/totals.py")
        self.branch("serpette/2-theirs", "orders/totals.py")
        self.assertEqual(self.run_script("scope.py", "check", "serpette/1-mine")["outside"], [])
        refused = self.run_script("scope.py", "check", "serpette/2-theirs", code=1)
        self.assertIn("orders/totals.py", refused)
        self.assertIn("@org/orders", refused, "it names who owns the file")
        self.branch("serpette/4-new", "payments/shared_dates.py")
        self.assertEqual(self.run_script("scope.py", "check", "serpette/4-new")["outside"], [], "a file the run adds is its own")

    def test_one_setting_overrides_the_profile(self):
        self.write(".serpette/config.yaml", "action: full\n")
        out = self.run_script("scope.py")
        self.assertEqual((out["profile"], out["vision"], out["action"]), ("mine", "touched", "full"))


class Team(Base):
    config = "profile: team\nplatform: local\nowner: [@org/payments]\n"

    def test_area_from_the_ownership_file_and_the_last_pattern_wins(self):
        out = self.run_script("scope.py")
        self.assertEqual((out["vision"], out["action"]), ("area", "full"))
        self.assertEqual(out["vision_files"], ["payments/draft.py", "payments/legacy.py", "payments/refund.py", "payments/totals.py"])
        self.assertEqual(out["reach_files"], out["vision_files"])

    def test_area_from_paths_leaves_out_files_someone_else_owns(self):
        self.write(".serpette/config.yaml", self.config + "scope: [payments/, docs/]\n")
        out = self.run_script("scope.py")
        self.assertIn("payments/shared_rates.py", out["vision_files"])
        self.assertNotIn("payments/shared_rates.py", out["reach_files"], "inside our folder, owned by another team")
        self.assertNotIn("docs/notes.md", out["reach_files"])
        self.branch("serpette/3-rates", "payments/shared_rates.py")
        self.assertIn("payments/shared_rates.py", self.run_script("scope.py", "check", "serpette/3-rates", code=1))
        self.branch("serpette/5-new", "orders/new_helper.py")
        self.assertIn("orders/new_helper.py", self.run_script("scope.py", "check", "serpette/5-new", code=1), "a new file in another team's folder")

    def test_without_an_ownership_file_nothing_is_refused_on_ownership(self):
        self.git("rm", "-q", "CODEOWNERS")
        self.write(".serpette/config.yaml", self.config + "scope: [payments/]\n")
        out = self.run_script("scope.py")
        self.assertIn("payments/shared_rates.py", out["reach_files"])

    def test_owners_of_a_file(self):
        out = self.run_script("scope.py", "owners", "payments/totals.py", "payments/shared_rates.py", "docs/notes.md")
        self.assertEqual(out["owners"], {"payments/totals.py": ["@org/payments"], "payments/shared_rates.py": ["@org/orders"],
                                         "docs/notes.md": ["@org/everyone"]})


class Profiles(Base):
    def test_each_profile_sets_vision_action_and_where_findings_go(self):
        for profile, expected in (("repo", ("all", "report", "github")), ("solo", ("all", "full", "github"))):
            self.write(".serpette/config.yaml", f"profile: {profile}\n")
            out = self.run_script("scope.py")
            self.assertEqual((out["vision"], out["action"], out["platform"]), expected, profile)
            self.assertEqual((out["vision_files"], out["reach_files"]), ("all", "all"))

    def test_combinations_that_cannot_work_are_refused(self):
        for config, says in (("vision: area\n", "scope"), ("profile: team\nscope: [payments/]\n", "scope_name"),
                             ("profile: team\nplatform: local\nscope: [nowhere/]\n", "no file")):
            self.write(".serpette/config.yaml", config)
            self.assertIn(says, self.run_script("scope.py", code=2), config)
            self.assertIn(says, self.run_script("change_budget.py", code=2), config)

    def test_settings_refuses_a_combination_before_writing_it(self):
        self.assertIn("scope", self.run_script("settings.py", "set", "vision", "area", code=2))
        self.assertFalse((self.repo / ".serpette/config.yaml").exists())
        self.run_script("settings.py", "set", "scope", "payments/")
        out = self.run_script("settings.py", "set", "vision", "area")
        self.assertEqual((out["was"], out["now"]), ("touched", "area"))
        self.assertIn("scope_name", self.run_script("settings.py", "set", "profile", "repo", code=2), "an area on a shared tracker")
        self.run_script("settings.py", "set", "scope_name", "payments")
        changed = self.run_script("settings.py", "set", "profile", "repo")
        self.assertEqual(changed["sets"], {"action": "report", "platform": "github"})
        self.assertEqual(changed["overridden_in_file"], ["vision"])


if __name__ == "__main__":
    unittest.main()
