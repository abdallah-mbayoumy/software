"""Adapter Pattern (Bonus 1D) for unified CSV / JSON Data Export (FR-22)."""
import csv
import io
import json
from abc import ABC, abstractmethod


class DataExporter(ABC):
    """Target interface used by controllers to export records in any format."""

    @abstractmethod
    def export(self, records: list[dict]) -> tuple[str, str, str]:
        """Return (payload_string, mimetype, file_extension)."""


class CSVExporterAdapter(DataExporter):
    """Adapts Python's csv.DictWriter to the DataExporter interface."""

    def export(self, records: list[dict]) -> tuple[str, str, str]:
        output = io.StringIO()
        if records:
            fieldnames = list(records[0].keys())
            writer = csv.DictWriter(output, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(records)
        return output.getvalue(), "text/csv", "csv"


class JSONExporterAdapter(DataExporter):
    """Adapts Python's json.dumps to the DataExporter interface."""

    def export(self, records: list[dict]) -> tuple[str, str, str]:
        payload = json.dumps({"count": len(records), "records": records}, indent=2)
        return payload, "application/json", "json"


def get_exporter(fmt: str) -> DataExporter:
    if (fmt or "").lower() == "json":
        return JSONExporterAdapter()
    return CSVExporterAdapter()
