"""
Subdomain Enumeration Module (GUI).
"""

import re
import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.subdomain_logic import COMMON_SUBDOMAINS, resolve_subdomain, query_crt_sh


class SubdomainEnumModule(ModuleTab):
    """Subdomain enumeration module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\U0001f578 Subdomain Enumeration",
            description="Discover subdomains via DNS brute-forcing and certificate transparency logs (crt.sh).",
        )
        self._running = False
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="Domain:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.domain_entry = StyledEntry(row, placeholder="example.com", width=30)
        self.domain_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.domain_entry.bind("<Return>", lambda e: self._run_enum())

        StyledButton(row, text="\U0001f578 Enumerate", command=self._run_enum).pack(side="left", padx=2)
        StyledButton(
            row, text="\U0001f4dc CT Logs Only", command=self._run_ct_only, color=COLORS["accent_purple"]
        ).pack(side="left", padx=2)
        self.stop_btn = StyledButton(
            row, text="\u25a0 Stop", command=self._stop, color=COLORS["accent_red"]
        )
        self.stop_btn.pack(side="left", padx=2)

        self.progress_var = tk.StringVar(value="")
        tk.Label(
            self.input_frame,
            textvariable=self.progress_var,
            font=FONTS["body_small"],
            fg=COLORS["text_muted"],
            bg=COLORS["bg_dark"],
        ).pack(anchor="w", padx=5)

    def _get_domain(self):
        domain = self.domain_entry.get_value()
        domain = re.sub(r"^https?://", "", domain).split("/")[0].strip()
        return domain

    def _run_enum(self):
        domain = self._get_domain()
        if not domain:
            self.result_text.clear()
            self.result_text.append_error("Please enter a domain.")
            return

        self._running = True
        self.result_text.clear()
        self.result_text.append_header(f"Subdomain Enumeration: {domain}")
        self.result_text.append_info("Phase 1: Querying certificate transparency logs...")
        self.progress_var.set("Querying crt.sh...")
        threading.Thread(target=self._enum_worker, args=(domain,), daemon=True).start()

    def _run_ct_only(self):
        domain = self._get_domain()
        if not domain:
            self.result_text.clear()
            self.result_text.append_error("Please enter a domain.")
            return

        self._running = True
        self.result_text.clear()
        self.result_text.append_header(f"CT Log Search: {domain}")
        self.result_text.append_info("Querying crt.sh certificate transparency logs...")
        self.progress_var.set("Querying crt.sh...")
        threading.Thread(target=self._ct_worker, args=(domain,), daemon=True).start()

    def _ct_worker(self, domain):
        ct_results = query_crt_sh(domain)

        def display():
            if ct_results:
                self.result_text.append_info(f"Found {len(ct_results)} subdomains in CT logs:\n")
                for sub in ct_results:
                    self.result_text.append_success(sub)
            else:
                self.result_text.append_warning("No subdomains found in CT logs.")
            self.progress_var.set(f"Complete: {len(ct_results)} subdomains from CT logs")
            self._running = False

        self.result_text.after(0, display)
        self.store_result({"type": "subdomain_ct", "domain": domain, "results": ct_results})

    def _enum_worker(self, domain):
        found_subdomains = {}

        ct_results = query_crt_sh(domain)

        def show_ct():
            if ct_results:
                self.result_text.append_success(f"CT logs returned {len(ct_results)} subdomains\n")
                for sub in ct_results:
                    self.result_text.append(f"    {sub}\n", "value")
            else:
                self.result_text.append_warning("No CT log results.")
            self.result_text.append("\n")
            self.result_text.append_info("Phase 2: DNS brute-force enumeration...\n")

        self.result_text.after(0, show_ct)

        for sub in ct_results:
            if not self._running:
                break
            prefix = sub.replace(f".{domain}", "")
            result = resolve_subdomain(prefix, domain)
            if result:
                found_subdomains[result[0]] = result[1]

        from concurrent.futures import ThreadPoolExecutor, as_completed

        total = len(COMMON_SUBDOMAINS)
        checked = 0

        with ThreadPoolExecutor(max_workers=20) as executor:
            futures = {
                executor.submit(resolve_subdomain, sub, domain): sub
                for sub in COMMON_SUBDOMAINS
            }

            for future in as_completed(futures):
                if not self._running:
                    break

                checked += 1
                result = future.result()

                if result and result[0] not in found_subdomains:
                    fqdn, ips = result
                    found_subdomains[fqdn] = ips
                    self.result_text.after(
                        0, self.result_text.append_success, f"{fqdn} -> {', '.join(ips)}"
                    )

                self.progress_var.set(
                    f"DNS brute-force: {checked}/{total} | Found: {len(found_subdomains)}"
                )

        self._running = False

        def show_summary():
            self.result_text.append(f"\n{'=' * 60}\n", "separator")
            self.result_text.append("  SUMMARY\n", "header")
            self.result_text.append(f"{'=' * 60}\n\n", "separator")
            self.result_text.append_kv("  Domain", domain)
            self.result_text.append_kv("  Total Subdomains Found", str(len(found_subdomains)))
            self.result_text.append("\n")

            if found_subdomains:
                self.result_text.append("  [All Discovered Subdomains]\n", "highlight")
                for fqdn in sorted(found_subdomains.keys()):
                    ips = found_subdomains[fqdn]
                    self.result_text.append_kv(f"    {fqdn}", ", ".join(ips))

            self.progress_var.set(f"Complete: {len(found_subdomains)} subdomains discovered")

        self.result_text.after(0, show_summary)
        self.store_result({
            "type": "subdomain_enum",
            "domain": domain,
            "subdomains": {k: v for k, v in found_subdomains.items()},
        })

    def _stop(self):
        self._running = False
        self.progress_var.set("Stopped.")
