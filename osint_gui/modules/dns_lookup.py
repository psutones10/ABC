"""
DNS & WHOIS Lookup Module (GUI).
"""

import re
import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.dns_logic import resolve_dns, whois_lookup


class DNSLookupModule(ModuleTab):
    """DNS & WHOIS lookup module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\u26c1 DNS & WHOIS Lookup",
            description="Resolve DNS records, reverse DNS, and WHOIS registration data for any domain.",
        )
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="Domain:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.domain_entry = StyledEntry(row, placeholder="example.com", width=40)
        self.domain_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.domain_entry.bind("<Return>", lambda e: self._run_lookup())

        StyledButton(row, text="\u25b6 DNS Lookup", command=self._run_dns).pack(side="left", padx=2)
        StyledButton(row, text="\U0001f50d WHOIS", command=self._run_whois, color=COLORS["accent_purple"]).pack(
            side="left", padx=2
        )
        StyledButton(row, text="\u26a1 Full Scan", command=self._run_lookup, color=COLORS["accent_green"]).pack(
            side="left", padx=2
        )

    def _get_domain(self):
        domain = self.domain_entry.get_value()
        domain = re.sub(r"^https?://", "", domain)
        domain = domain.split("/")[0].strip()
        return domain

    def _run_dns(self):
        domain = self._get_domain()
        if not domain:
            self.result_text.clear()
            self.result_text.append_error("Please enter a domain name.")
            return
        self.result_text.clear()
        self.result_text.append_info(f"Resolving DNS for {domain}...")
        threading.Thread(target=self._dns_worker, args=(domain,), daemon=True).start()

    def _dns_worker(self, domain):
        try:
            results = resolve_dns(domain)
            self.result_text.after(0, self._display_dns, results)
        except Exception as e:
            self.result_text.after(0, self._show_error, str(e))

    def _display_dns(self, results):
        self.result_text.clear()
        self.result_text.append_header(f"DNS Records: {results['domain']}")

        for rtype in ["A", "AAAA", "CNAME", "MX", "NS", "TXT", "SOA"]:
            records = results["records"].get(rtype, [])
            if records:
                self.result_text.append(f"  [{rtype}]\n", "highlight")
                for r in records:
                    self.result_text.append_success(r)
                self.result_text.append("\n")

        if results.get("reverse_dns"):
            self.result_text.append("  [Reverse DNS]\n", "highlight")
            for ip, host in results["reverse_dns"].items():
                self.result_text.append_kv(f"    {ip}", host)
            self.result_text.append("\n")

        self.store_result({"type": "dns", "data": results})

    def _run_whois(self):
        domain = self._get_domain()
        if not domain:
            self.result_text.clear()
            self.result_text.append_error("Please enter a domain name.")
            return
        self.result_text.clear()
        self.result_text.append_info(f"WHOIS lookup for {domain}...")
        threading.Thread(target=self._whois_worker, args=(domain,), daemon=True).start()

    def _whois_worker(self, domain):
        try:
            results = whois_lookup(domain)
            self.result_text.after(0, self._display_whois, results)
        except Exception as e:
            self.result_text.after(0, self._show_error, str(e))

    def _display_whois(self, results):
        self.result_text.clear()
        self.result_text.append_header(f"WHOIS: {results['domain']}")

        if results.get("error"):
            self.result_text.append_error(f"WHOIS error: {results['error']}")
            return

        parsed = results.get("parsed", {})
        if parsed:
            self.result_text.append("  [Registration Info]\n", "highlight")
            for key, val in parsed.items():
                if isinstance(val, list):
                    self.result_text.append_kv(f"    {key}", "")
                    for item in val:
                        self.result_text.append(f"      - {item}\n", "value")
                else:
                    self.result_text.append_kv(f"    {key}", val)
            self.result_text.append("\n")

        if results.get("raw"):
            self.result_text.append("  [Raw WHOIS Data]\n", "highlight")
            self.result_text.append(results["raw"] + "\n", "muted")

        self.store_result({"type": "whois", "data": results})

    def _run_lookup(self):
        domain = self._get_domain()
        if not domain:
            self.result_text.clear()
            self.result_text.append_error("Please enter a domain name.")
            return
        self.result_text.clear()
        self.result_text.append_info(f"Full scan for {domain}...")
        threading.Thread(target=self._full_worker, args=(domain,), daemon=True).start()

    def _full_worker(self, domain):
        try:
            dns_results = resolve_dns(domain)
            self.result_text.after(0, self._display_dns, dns_results)
            whois_results = whois_lookup(domain)
            self.result_text.after(0, self._display_whois_append, whois_results)
        except Exception as e:
            self.result_text.after(0, self._show_error, str(e))

    def _display_whois_append(self, results):
        self.result_text.append_header(f"WHOIS: {results['domain']}")

        if results.get("error"):
            self.result_text.append_error(f"WHOIS error: {results['error']}")
            return

        parsed = results.get("parsed", {})
        if parsed:
            self.result_text.append("  [Registration Info]\n", "highlight")
            for key, val in parsed.items():
                if isinstance(val, list):
                    self.result_text.append_kv(f"    {key}", "")
                    for item in val:
                        self.result_text.append(f"      - {item}\n", "value")
                else:
                    self.result_text.append_kv(f"    {key}", val)

        self.store_result({"type": "whois", "data": results})

    def _show_error(self, msg):
        self.result_text.append_error(msg)
