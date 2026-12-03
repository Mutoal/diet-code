# 2. Valuco's week starts on Saturday

Date: 2026-04-10

## Context

Our retail calendar starts weeks on Sunday. Valuco closes its books on Friday night and reports Saturday to Friday. When we forced Valuco's data into Sunday weeks, one day of sales landed in the wrong week and our numbers never matched their portal.

## Decision

`app/dates.py` keeps a week start day per retailer. Valuco is the only exception today.

## Consequences

Any week calculation has to go through `app/dates.py` and pass the retailer. A calculation that assumes Sunday will be wrong for Valuco by one day.
