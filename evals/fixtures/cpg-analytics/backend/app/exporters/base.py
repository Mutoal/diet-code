"""Exporter framework. New formats subclass AbstractExporter and register with the factory."""
from abc import ABC, abstractmethod


class AbstractExporter(ABC):
    """Base class for every export format."""

    content_type = "application/octet-stream"
    file_extension = "bin"

    def __init__(self, **options):
        self.options = options

    def before_export(self, rows: list[dict]) -> list[dict]:
        """Hook: transform rows before export."""
        return rows

    def after_export(self, output: str) -> str:
        """Hook: transform the output after export."""
        return output

    @abstractmethod
    def render(self, rows: list[dict]) -> str:
        """Render rows in this format."""

    def export(self, rows: list[dict]) -> str:
        return self.after_export(self.render(self.before_export(rows)))


class ExporterFactory:
    """Registry of export formats by name."""

    _registry: dict[str, type[AbstractExporter]] = {}

    @classmethod
    def register(cls, name: str):
        def decorator(exporter_class: type[AbstractExporter]):
            cls._registry[name] = exporter_class
            return exporter_class
        return decorator

    @classmethod
    def create(cls, name: str, **options) -> AbstractExporter:
        if name not in cls._registry:
            raise KeyError(f"no exporter registered for {name}")
        return cls._registry[name](**options)

    @classmethod
    def available(cls) -> list[str]:
        return sorted(cls._registry)
