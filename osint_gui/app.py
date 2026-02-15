"""
OSINT GUI - Main Application

The primary application window that assembles all modules into a
tabbed interface with a dark cyber theme.
"""

import tkinter as tk
from tkinter import ttk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import StyledFrame, StatusBar
from osint_gui.modules.dns_lookup import DNSLookupModule
from osint_gui.modules.username_recon import UsernameReconModule
from osint_gui.modules.email_intel import EmailIntelModule
from osint_gui.modules.ip_geolocation import IPGeoModule
from osint_gui.modules.subdomain_enum import SubdomainEnumModule
from osint_gui.modules.hash_lookup import HashLookupModule
from osint_gui.modules.http_headers import HTTPHeadersModule
from osint_gui.modules.export import ExportModule


class OSINTApp:
    """Main OSINT GUI application."""

    APP_TITLE = "OSINT GUI \u2014 Open Source Intelligence Toolkit"
    APP_WIDTH = 1100
    APP_HEIGHT = 750

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(self.APP_TITLE)
        self.root.geometry(f"{self.APP_WIDTH}x{self.APP_HEIGHT}")
        self.root.minsize(900, 600)
        self.root.configure(bg=COLORS["bg_dark"])

        # Try to set icon (fail silently if not available)
        try:
            self.root.iconname("OSINT")
        except Exception:
            pass

        self._apply_theme()
        self._build_ui()
        self.modules = {}

    def _apply_theme(self):
        """Configure ttk styles for the dark theme."""
        style = ttk.Style()
        style.theme_use("default")

        # Notebook (tab bar)
        style.configure(
            "Dark.TNotebook",
            background=COLORS["bg_dark"],
            borderwidth=0,
            tabmargins=[0, 0, 0, 0],
        )

        style.configure(
            "Dark.TNotebook.Tab",
            background=COLORS["tab_inactive"],
            foreground=COLORS["text_secondary"],
            padding=[14, 6],
            font=FONTS["body"],
            borderwidth=0,
        )

        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", COLORS["tab_active"]), ("active", COLORS["bg_light"])],
            foreground=[("selected", COLORS["accent_cyan"]), ("active", COLORS["text_primary"])],
            expand=[("selected", [0, 0, 0, 2])],
        )

        # Scrollbar
        style.configure(
            "Dark.Vertical.TScrollbar",
            background=COLORS["scrollbar_fg"],
            troughcolor=COLORS["scrollbar_bg"],
            borderwidth=0,
            arrowsize=0,
        )

    def _build_ui(self):
        """Build the main application UI."""
        # Title bar
        title_bar = StyledFrame(self.root, bg=COLORS["bg_medium"])
        title_bar.pack(fill="x")

        # Title row
        title_row = StyledFrame(title_bar, bg=COLORS["bg_medium"])
        title_row.pack(fill="x", padx=15, pady=(10, 2))

        tk.Label(
            title_row,
            text="\U0001f50d OSINT GUI",
            font=FONTS["title"],
            fg=COLORS["accent_cyan"],
            bg=COLORS["bg_medium"],
        ).pack(side="left")

        tk.Label(
            title_row,
            text="v1.0.0",
            font=FONTS["body_small"],
            fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"],
        ).pack(side="left", padx=(8, 0), pady=(6, 0))

        # Subtitle
        tk.Label(
            title_bar,
            text="Open Source Intelligence Toolkit \u2014 Reconnaissance & Analysis",
            font=FONTS["body_small"],
            fg=COLORS["text_muted"],
            bg=COLORS["bg_medium"],
        ).pack(anchor="w", padx=15, pady=(0, 8))

        # Separator
        tk.Frame(self.root, bg=COLORS["accent_blue"], height=2).pack(fill="x")

        # Main notebook with tabs
        self.notebook = ttk.Notebook(self.root, style="Dark.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=0, pady=0)

        # Create module tabs
        tab_defs = [
            ("\u26c1 DNS/WHOIS", DNSLookupModule),
            ("\U0001f464 Username", UsernameReconModule),
            ("\u2709 Email Intel", EmailIntelModule),
            ("\U0001f30d IP Geo", IPGeoModule),
            ("\U0001f578 Subdomains", SubdomainEnumModule),
            ("# Hashes", HashLookupModule),
            ("\U0001f4e1 Headers", HTTPHeadersModule),
        ]

        for label, module_class in tab_defs:
            frame = StyledFrame(self.notebook)
            module = module_class(frame)
            module.pack(fill="both", expand=True)
            self.notebook.add(frame, text=f"  {label}  ")
            self.modules[label] = module

        # Export tab (needs access to all modules)
        export_frame = StyledFrame(self.notebook)
        export_module = ExportModule(export_frame, self._get_all_results)
        export_module.pack(fill="both", expand=True)
        self.notebook.add(export_frame, text="  \U0001f4be Export  ")
        self.modules["export"] = export_module

        # Status bar
        self.status_bar = StatusBar(self.root)
        self.status_bar.pack(fill="x", side="bottom")

    def _get_all_results(self):
        """Collect results from all modules."""
        all_results = []
        for module in self.modules.values():
            results = module.get_results_data()
            if results:
                all_results.extend(results)
        return all_results

    def run(self):
        """Start the application main loop."""
        # Center window on screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"+{x}+{y}")

        self.root.mainloop()


def main():
    """Entry point for the OSINT GUI application."""
    app = OSINTApp()
    app.run()


if __name__ == "__main__":
    main()
