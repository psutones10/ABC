"""
HTTP Header Analysis Module (GUI).
"""

import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.headers_logic import (
    SECURITY_HEADERS,
    fetch_headers,
    detect_technologies,
    check_security_headers,
    check_info_leaks,
)


class HTTPHeadersModule(ModuleTab):
    """HTTP header analysis module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\U0001f4e1 HTTP Header Analysis",
            description="Analyze HTTP response headers for security issues, technology detection, and info leaks.",
        )
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="URL:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.url_entry = StyledEntry(row, placeholder="https://example.com", width=45)
        self.url_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.url_entry.bind("<Return>", lambda e: self._run_analysis())

        StyledButton(row, text="\U0001f4e1 Analyze", command=self._run_analysis).pack(side="left", padx=2)

    def _run_analysis(self):
        url = self.url_entry.get_value()
        if not url:
            self.result_text.clear()
            self.result_text.append_error("Please enter a URL.")
            return

        self.result_text.clear()
        self.result_text.append_info(f"Fetching headers from {url}...")
        threading.Thread(target=self._analysis_worker, args=(url,), daemon=True).start()

    def _analysis_worker(self, url):
        try:
            results = fetch_headers(url)
            self.result_text.after(0, self._display_results, results)
        except Exception as e:
            self.result_text.after(0, self.result_text.append_error, str(e))

    def _display_results(self, results):
        self.result_text.clear()
        self.result_text.append_header(f"HTTP Header Analysis: {results['url']}")

        if results.get("error") and not results.get("headers"):
            self.result_text.append_error(results["error"])
            return

        status = results.get("status_code", "Unknown")
        self.result_text.append("  [Response Status]\n", "highlight")
        if status and 200 <= status < 300:
            self.result_text.append_success(f"HTTP {status}")
        elif status and 300 <= status < 400:
            self.result_text.append_info(f"HTTP {status} (Redirect)")
        elif status and status >= 400:
            self.result_text.append_error(f"HTTP {status}")
        self.result_text.append("\n")

        if results.get("redirect_chain"):
            self.result_text.append("  [Redirect Chain]\n", "highlight")
            for r in results["redirect_chain"]:
                self.result_text.append(f"    {r['code']} ", "warning")
                self.result_text.append(f"{r['from']} -> {r['to']}\n", "value")
            self.result_text.append("\n")

        headers = results.get("headers", {})

        self.result_text.append("  [Response Headers]\n", "highlight")
        for key, value in sorted(headers.items()):
            self.result_text.append(f"    {key}: ", "key")
            self.result_text.append(f"{value}\n", "value")
        self.result_text.append("\n")

        present, missing = check_security_headers(headers)

        self.result_text.append("  [Security Headers - Present]\n", "highlight")
        if present:
            for header, value, info in present:
                self.result_text.append_success(f"{header}")
                self.result_text.append(f"      Value: {value}\n", "muted")
        else:
            self.result_text.append_warning("No security headers detected!")
        self.result_text.append("\n")

        self.result_text.append("  [Security Headers - Missing]\n", "highlight")
        if missing:
            for header, info in missing:
                severity = info["severity"]
                if severity == "high":
                    self.result_text.append_error(f"{header} [{severity.upper()}]")
                elif severity == "medium":
                    self.result_text.append_warning(f"{header} [{severity.upper()}]")
                else:
                    self.result_text.append_info(f"{header} [{severity.upper()}]")
                self.result_text.append(f"      {info['description']}\n", "muted")
        else:
            self.result_text.append_success("All major security headers present!")
        self.result_text.append("\n")

        total = len(SECURITY_HEADERS)
        found = len(present)
        score = int((found / total) * 100) if total > 0 else 0
        self.result_text.append("  [Security Score]\n", "highlight")
        if score >= 80:
            self.result_text.append_success(f"Score: {score}/100 ({found}/{total} headers)")
        elif score >= 50:
            self.result_text.append_warning(f"Score: {score}/100 ({found}/{total} headers)")
        else:
            self.result_text.append_error(f"Score: {score}/100 ({found}/{total} headers)")
        self.result_text.append("\n")

        techs = detect_technologies(headers)
        if techs:
            self.result_text.append("  [Detected Technologies]\n", "highlight")
            for tech_name, evidence in techs:
                self.result_text.append_info(f"{tech_name}")
                self.result_text.append(f"      Evidence: {evidence}\n", "muted")
            self.result_text.append("\n")

        leaks = check_info_leaks(headers)
        if leaks:
            self.result_text.append("  [Information Leakage]\n", "highlight")
            for header, value in leaks:
                self.result_text.append_warning(f"{header}: {value}")
            self.result_text.append("\n")

        if results.get("ssl_info"):
            ssl_info = results["ssl_info"]
            self.result_text.append("  [SSL/TLS Certificate]\n", "highlight")
            subj = ssl_info.get("subject", {})
            self.result_text.append_kv("    Common Name", subj.get("commonName", "N/A"))
            self.result_text.append_kv("    Organization", subj.get("organizationName", "N/A"))

            issuer = ssl_info.get("issuer", {})
            self.result_text.append_kv("    Issuer", issuer.get("organizationName", "N/A"))
            self.result_text.append_kv("    Issuer CN", issuer.get("commonName", "N/A"))

            self.result_text.append_kv("    Valid From", ssl_info.get("not_before", "N/A"))
            self.result_text.append_kv("    Valid Until", ssl_info.get("not_after", "N/A"))
            self.result_text.append_kv("    Serial", ssl_info.get("serial", "N/A"))

            san = ssl_info.get("san", [])
            if san:
                self.result_text.append("    SANs:\n", "key")
                for name in san[:20]:
                    self.result_text.append(f"      - {name}\n", "value")
                if len(san) > 20:
                    self.result_text.append(f"      ... and {len(san) - 20} more\n", "muted")

        self.store_result({"type": "http_headers", "data": results})
