"""
Email Intelligence Module (GUI).
"""

import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.email_logic import (
    validate_email,
    check_mx_records,
    check_domain_a_record,
    get_gravatar_info,
    identify_email_provider,
)


class EmailIntelModule(ModuleTab):
    """Email intelligence analysis module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\u2709 Email Intelligence",
            description="Analyze email addresses for domain info, mail servers, provider detection, and linked accounts.",
        )
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="Email:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.email_entry = StyledEntry(row, placeholder="user@example.com", width=35)
        self.email_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.email_entry.bind("<Return>", lambda e: self._run_analysis())

        StyledButton(row, text="\U0001f50e Analyze", command=self._run_analysis).pack(side="left", padx=2)

    def _run_analysis(self):
        email = self.email_entry.get_value()
        if not email:
            self.result_text.clear()
            self.result_text.append_error("Please enter an email address.")
            return

        self.result_text.clear()
        self.result_text.append_info(f"Analyzing {email}...")
        threading.Thread(target=self._analysis_worker, args=(email,), daemon=True).start()

    def _analysis_worker(self, email):
        try:
            results = {"email": email}

            parsed = validate_email(email)
            if not parsed:
                self.result_text.after(0, self._show_invalid, email)
                return
            results["parsed"] = parsed

            mx = check_mx_records(parsed["domain"])
            results["mx_records"] = mx

            a_records = check_domain_a_record(parsed["domain"])
            results["a_records"] = a_records

            provider = identify_email_provider(mx, parsed["domain"])
            results["provider"] = provider

            gravatar = get_gravatar_info(email)
            results["gravatar"] = gravatar

            self.result_text.after(0, self._display_results, results)

        except Exception as e:
            self.result_text.after(0, self.result_text.append_error, str(e))

    def _show_invalid(self, email):
        self.result_text.clear()
        self.result_text.append_header("Email Analysis")
        self.result_text.append_error(f"Invalid email format: {email}")

    def _display_results(self, results):
        self.result_text.clear()
        parsed = results["parsed"]

        self.result_text.append_header(f"Email Intelligence: {results['email']}")

        self.result_text.append("  [Email Breakdown]\n", "highlight")
        self.result_text.append_kv("    Full Address", results["email"])
        self.result_text.append_kv("    Local Part", parsed["local_part"])
        self.result_text.append_kv("    Domain", parsed["domain"])
        self.result_text.append_kv("    TLD", parsed["tld"])
        self.result_text.append("\n")

        self.result_text.append("  [Email Provider]\n", "highlight")
        self.result_text.append_kv("    Provider", results["provider"])
        self.result_text.append("\n")

        self.result_text.append("  [MX Records]\n", "highlight")
        if results["mx_records"]:
            for mx in results["mx_records"]:
                self.result_text.append_success(f"  {mx}")
        else:
            self.result_text.append_warning("  No MX records found")
        self.result_text.append("\n")

        self.result_text.append("  [Domain A Records]\n", "highlight")
        if results["a_records"]:
            for ip in results["a_records"]:
                self.result_text.append_success(f"  {ip}")
        else:
            self.result_text.append_warning("  No A records found")
        self.result_text.append("\n")

        grav = results["gravatar"]
        self.result_text.append("  [Gravatar]\n", "highlight")
        self.result_text.append_kv("    MD5 Hash", grav["hash"])
        self.result_text.append_kv("    Has Avatar", "Yes" if grav["has_avatar"] else "No")

        if grav.get("profile"):
            p = grav["profile"]
            if p.get("display_name"):
                self.result_text.append_kv("    Display Name", p["display_name"])
            if p.get("about"):
                self.result_text.append_kv("    About", p["about"])
            if p.get("location"):
                self.result_text.append_kv("    Location", p["location"])
            if p.get("urls"):
                self.result_text.append("    URLs:\n", "key")
                for u in p["urls"]:
                    self.result_text.append(f"      - {u}\n", "value")
            if p.get("accounts"):
                self.result_text.append("    Linked Accounts:\n", "key")
                for a in p["accounts"]:
                    self.result_text.append(f"      - {a['service']}: {a['url']}\n", "value")

        self.store_result({"type": "email", "data": results})
