"""
Export & Reporting Module

Exports collected OSINT results to various formats: JSON, CSV, and
formatted text reports.
"""

import csv
import io
import json
import os
import tkinter as tk
from datetime import datetime
from tkinter import filedialog

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledButton, StyledFrame


class ExportModule(ModuleTab):
    """Export and reporting module."""

    def __init__(self, parent, get_all_results_fn):
        super().__init__(
            parent,
            title="\U0001f4be Export & Reports",
            description="Export collected OSINT data to JSON, CSV, or formatted text reports.",
        )
        self._get_all_results = get_all_results_fn
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row,
            text="Export collected results from all modules:",
            font=FONTS["body"],
            fg=COLORS["text_secondary"],
            bg=COLORS["bg_dark"],
        ).pack(side="left", padx=(0, 15))

        StyledButton(
            row, text="\U0001f4c4 JSON", command=self._export_json
        ).pack(side="left", padx=3)

        StyledButton(
            row, text="\U0001f4ca CSV", command=self._export_csv, color=COLORS["accent_green"]
        ).pack(side="left", padx=3)

        StyledButton(
            row, text="\U0001f4dd Text Report", command=self._export_text, color=COLORS["accent_purple"]
        ).pack(side="left", padx=3)

        StyledButton(
            row, text="\U0001f4cb Preview", command=self._preview, color=COLORS["accent_orange"]
        ).pack(side="left", padx=3)

    def _collect_results(self):
        """Collect results from all modules."""
        return self._get_all_results()

    def _export_json(self):
        results = self._collect_results()
        if not results:
            self.result_text.clear()
            self.result_text.append_warning("No results to export. Run some scans first.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"osint_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
        )

        if not filepath:
            return

        report = {
            "report_info": {
                "tool": "OSINT GUI v1.0.0",
                "generated_at": datetime.now().isoformat(),
                "total_results": len(results),
            },
            "results": results,
        }

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2, default=str)

            self.result_text.clear()
            self.result_text.append_header("Export Complete")
            self.result_text.append_success(f"Saved JSON report to:")
            self.result_text.append(f"    {filepath}\n", "value")
            self.result_text.append_kv("    Records", str(len(results)))
            self.result_text.append_kv("    File Size", f"{os.path.getsize(filepath):,} bytes")
        except Exception as e:
            self.result_text.clear()
            self.result_text.append_error(f"Export failed: {e}")

    def _export_csv(self):
        results = self._collect_results()
        if not results:
            self.result_text.clear()
            self.result_text.append_warning("No results to export. Run some scans first.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"osint_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        )

        if not filepath:
            return

        try:
            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Type", "Timestamp", "Key", "Value"])

                timestamp = datetime.now().isoformat()
                for result in results:
                    rtype = result.get("type", "unknown")
                    data = result.get("data", result)
                    self._flatten_to_csv(writer, rtype, timestamp, data)

            self.result_text.clear()
            self.result_text.append_header("Export Complete")
            self.result_text.append_success(f"Saved CSV report to:")
            self.result_text.append(f"    {filepath}\n", "value")
            self.result_text.append_kv("    Records", str(len(results)))
            self.result_text.append_kv("    File Size", f"{os.path.getsize(filepath):,} bytes")
        except Exception as e:
            self.result_text.clear()
            self.result_text.append_error(f"Export failed: {e}")

    def _flatten_to_csv(self, writer, rtype, timestamp, data, prefix=""):
        """Recursively flatten nested data to CSV rows."""
        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                if isinstance(value, (dict, list)):
                    self._flatten_to_csv(writer, rtype, timestamp, value, full_key)
                else:
                    writer.writerow([rtype, timestamp, full_key, str(value)])
        elif isinstance(data, list):
            for i, item in enumerate(data):
                full_key = f"{prefix}[{i}]"
                if isinstance(item, (dict, list)):
                    self._flatten_to_csv(writer, rtype, timestamp, item, full_key)
                else:
                    writer.writerow([rtype, timestamp, full_key, str(item)])

    def _export_text(self):
        results = self._collect_results()
        if not results:
            self.result_text.clear()
            self.result_text.append_warning("No results to export. Run some scans first.")
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            initialfile=f"osint_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        )

        if not filepath:
            return

        try:
            lines = []
            lines.append("=" * 70)
            lines.append("  OSINT INTELLIGENCE REPORT")
            lines.append("=" * 70)
            lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"  Tool: OSINT GUI v1.0.0")
            lines.append(f"  Total Findings: {len(results)}")
            lines.append("=" * 70)
            lines.append("")

            for i, result in enumerate(results, 1):
                rtype = result.get("type", "unknown")
                lines.append(f"--- Finding #{i} [{rtype.upper()}] ---")
                lines.append("")
                self._format_text_result(lines, result)
                lines.append("")

            lines.append("=" * 70)
            lines.append("  END OF REPORT")
            lines.append("=" * 70)

            with open(filepath, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))

            self.result_text.clear()
            self.result_text.append_header("Export Complete")
            self.result_text.append_success(f"Saved text report to:")
            self.result_text.append(f"    {filepath}\n", "value")
            self.result_text.append_kv("    Records", str(len(results)))
            self.result_text.append_kv("    File Size", f"{os.path.getsize(filepath):,} bytes")
        except Exception as e:
            self.result_text.clear()
            self.result_text.append_error(f"Export failed: {e}")

    def _format_text_result(self, lines, result, indent=2):
        """Format a result dict into readable text lines."""
        for key, value in result.items():
            prefix = " " * indent
            if isinstance(value, dict):
                lines.append(f"{prefix}{key}:")
                self._format_text_result(lines, value, indent + 2)
            elif isinstance(value, list):
                lines.append(f"{prefix}{key}:")
                for item in value:
                    if isinstance(item, dict):
                        self._format_text_result(lines, item, indent + 2)
                        lines.append("")
                    else:
                        lines.append(f"{prefix}  - {item}")
            else:
                lines.append(f"{prefix}{key}: {value}")

    def _preview(self):
        results = self._collect_results()
        self.result_text.clear()

        if not results:
            self.result_text.append_warning("No results to preview. Run some scans first.")
            return

        self.result_text.append_header("Results Preview")
        self.result_text.append_kv("  Total Results", str(len(results)))
        self.result_text.append("\n")

        type_counts = {}
        for r in results:
            rtype = r.get("type", "unknown")
            type_counts[rtype] = type_counts.get(rtype, 0) + 1

        self.result_text.append("  [Results by Type]\n", "highlight")
        for rtype, count in sorted(type_counts.items()):
            self.result_text.append_kv(f"    {rtype}", str(count))
        self.result_text.append("\n")

        self.result_text.append("  [Raw Data Preview]\n", "highlight")
        preview = json.dumps(results, indent=2, default=str)
        if len(preview) > 5000:
            preview = preview[:5000] + "\n... (truncated)"
        self.result_text.append(preview + "\n", "muted")
