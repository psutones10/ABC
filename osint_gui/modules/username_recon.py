"""
Username Reconnaissance Module (GUI).
"""

import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.username_logic import PLATFORMS, check_platform


class UsernameReconModule(ModuleTab):
    """Username reconnaissance across multiple platforms."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\U0001f464 Username Reconnaissance",
            description="Search for a username across 30+ platforms to find associated profiles.",
        )
        self._running = False
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="Username:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.username_entry = StyledEntry(row, placeholder="johndoe", width=30)
        self.username_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.username_entry.bind("<Return>", lambda e: self._run_search())

        self.search_btn = StyledButton(row, text="\U0001f50e Search All Platforms", command=self._run_search)
        self.search_btn.pack(side="left", padx=2)

        self.stop_btn = StyledButton(
            row, text="\u25a0 Stop", command=self._stop_search, color=COLORS["accent_red"]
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

    def _run_search(self):
        username = self.username_entry.get_value()
        if not username:
            self.result_text.clear()
            self.result_text.append_error("Please enter a username.")
            return
        if self._running:
            return

        self._running = True
        self.result_text.clear()
        self.result_text.append_header(f"Username Search: {username}")
        self.result_text.append_info(f"Scanning {len(PLATFORMS)} platforms...\n")
        self.progress_var.set(f"0/{len(PLATFORMS)} platforms checked")

        threading.Thread(target=self._search_worker, args=(username,), daemon=True).start()

    def _search_worker(self, username):
        found_count = 0
        checked = 0
        all_results = []

        from concurrent.futures import ThreadPoolExecutor, as_completed

        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = {
                executor.submit(check_platform, name, url, username, method): name
                for name, url, method in PLATFORMS
            }

            for future in as_completed(futures):
                if not self._running:
                    break

                result = future.result()
                platform, status, url, code = result
                checked += 1
                all_results.append(result)

                if status == "FOUND":
                    found_count += 1
                    self.result_text.after(
                        0, self.result_text.append_success, f"[{platform}] {url}"
                    )
                elif status == "NOT_FOUND":
                    self.result_text.after(
                        0, self.result_text.append, f"  [ ] {platform} - Not found\n", "muted"
                    )
                elif status == "BLOCKED":
                    self.result_text.after(
                        0, self.result_text.append_warning, f"[{platform}] Blocked (403)"
                    )
                elif status == "RATE_LIMITED":
                    self.result_text.after(
                        0, self.result_text.append_warning, f"[{platform}] Rate limited (429)"
                    )
                else:
                    self.result_text.after(
                        0, self.result_text.append, f"  [?] {platform} - Error ({code})\n", "muted"
                    )

                self.progress_var.set(f"{checked}/{len(PLATFORMS)} platforms checked | {found_count} found")

        self._running = False

        def show_summary():
            self.result_text.append(f"\n{'=' * 60}\n", "separator")
            self.result_text.append("  SUMMARY\n", "header")
            self.result_text.append(f"{'=' * 60}\n", "separator")
            self.result_text.append_kv("  Username", username)
            self.result_text.append_kv("  Platforms Checked", str(checked))
            self.result_text.append_kv("  Profiles Found", str(found_count))
            self.progress_var.set(f"Complete: {found_count} profiles found across {checked} platforms")

        self.result_text.after(0, show_summary)
        self.store_result({"type": "username", "username": username, "results": all_results})

    def _stop_search(self):
        self._running = False
        self.progress_var.set("Search stopped.")
