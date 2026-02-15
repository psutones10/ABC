"""
Reusable custom widgets for the OSINT GUI.
"""

import tkinter as tk
from tkinter import ttk
from osint_gui.theme import COLORS, FONTS


class StyledFrame(tk.Frame):
    """A frame with dark theme styling."""

    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", COLORS["bg_dark"])
        kwargs.setdefault("highlightthickness", 0)
        super().__init__(parent, **kwargs)


class CardFrame(tk.Frame):
    """A card-style frame with border and padding."""

    def __init__(self, parent, title=None, **kwargs):
        kwargs.setdefault("bg", COLORS["bg_medium"])
        kwargs.setdefault("highlightbackground", COLORS["border"])
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("padx", 15)
        kwargs.setdefault("pady", 10)
        super().__init__(parent, **kwargs)

        if title:
            lbl = tk.Label(
                self,
                text=title,
                font=FONTS["subheading"],
                fg=COLORS["accent_cyan"],
                bg=COLORS["bg_medium"],
                anchor="w",
            )
            lbl.pack(fill="x", pady=(0, 8))
            sep = tk.Frame(self, bg=COLORS["border"], height=1)
            sep.pack(fill="x", pady=(0, 8))


class StyledEntry(tk.Entry):
    """A styled text entry with dark theme."""

    def __init__(self, parent, placeholder="", **kwargs):
        kwargs.setdefault("bg", COLORS["bg_input"])
        kwargs.setdefault("fg", COLORS["text_primary"])
        kwargs.setdefault("insertbackground", COLORS["accent_cyan"])
        kwargs.setdefault("font", FONTS["mono"])
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("highlightbackground", COLORS["border"])
        kwargs.setdefault("highlightcolor", COLORS["accent_blue"])
        kwargs.setdefault("highlightthickness", 1)
        super().__init__(parent, **kwargs)

        self._placeholder = placeholder
        self._has_placeholder = False

        if placeholder:
            self.bind("<FocusIn>", self._on_focus_in)
            self.bind("<FocusOut>", self._on_focus_out)
            self._show_placeholder()

    def _show_placeholder(self):
        if not self.get():
            self._has_placeholder = True
            self.insert(0, self._placeholder)
            self.config(fg=COLORS["text_muted"])

    def _on_focus_in(self, _event):
        if self._has_placeholder:
            self.delete(0, tk.END)
            self.config(fg=COLORS["text_primary"])
            self._has_placeholder = False

    def _on_focus_out(self, _event):
        if not self.get():
            self._show_placeholder()

    def get_value(self):
        """Get value, returning empty string if placeholder is showing."""
        if self._has_placeholder:
            return ""
        return self.get().strip()


class StyledButton(tk.Button):
    """A styled button with hover effects."""

    def __init__(self, parent, text="", color=None, **kwargs):
        self._color = color or COLORS["accent_blue"]
        kwargs.setdefault("bg", self._color)
        kwargs.setdefault("fg", "#ffffff")
        kwargs.setdefault("font", FONTS["button"])
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("cursor", "hand2")
        kwargs.setdefault("padx", 16)
        kwargs.setdefault("pady", 6)
        kwargs.setdefault("activebackground", COLORS["accent_cyan"])
        kwargs.setdefault("activeforeground", "#ffffff")
        super().__init__(parent, text=text, **kwargs)

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, _event):
        self.config(bg=COLORS["accent_cyan"])

    def _on_leave(self, _event):
        self.config(bg=self._color)


class ResultText(tk.Text):
    """A styled read-only text area for displaying results."""

    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", COLORS["bg_dark"])
        kwargs.setdefault("fg", COLORS["text_primary"])
        kwargs.setdefault("font", FONTS["mono"])
        kwargs.setdefault("relief", "flat")
        kwargs.setdefault("highlightbackground", COLORS["border"])
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("insertbackground", COLORS["accent_cyan"])
        kwargs.setdefault("selectbackground", COLORS["highlight"])
        kwargs.setdefault("selectforeground", COLORS["text_primary"])
        kwargs.setdefault("wrap", "word")
        kwargs.setdefault("padx", 10)
        kwargs.setdefault("pady", 8)
        super().__init__(parent, **kwargs)

        # Configure tags for colored output
        self.tag_configure("header", foreground=COLORS["accent_cyan"], font=FONTS["mono_large"])
        self.tag_configure("key", foreground=COLORS["accent_blue"])
        self.tag_configure("value", foreground=COLORS["text_primary"])
        self.tag_configure("success", foreground=COLORS["accent_green"])
        self.tag_configure("warning", foreground=COLORS["accent_yellow"])
        self.tag_configure("error", foreground=COLORS["accent_red"])
        self.tag_configure("info", foreground=COLORS["accent_cyan"])
        self.tag_configure("muted", foreground=COLORS["text_muted"])
        self.tag_configure("highlight", foreground=COLORS["accent_purple"])
        self.tag_configure("separator", foreground=COLORS["border_light"])

    def clear(self):
        self.config(state="normal")
        self.delete("1.0", tk.END)

    def append(self, text, tag=None):
        self.config(state="normal")
        if tag:
            self.insert(tk.END, text, tag)
        else:
            self.insert(tk.END, text)
        self.see(tk.END)

    def append_header(self, text):
        self.append(f"\n{'=' * 60}\n", "separator")
        self.append(f"  {text}\n", "header")
        self.append(f"{'=' * 60}\n\n", "separator")

    def append_kv(self, key, value):
        self.append(f"  {key}: ", "key")
        self.append(f"{value}\n", "value")

    def append_success(self, text):
        self.append(f"  [+] {text}\n", "success")

    def append_warning(self, text):
        self.append(f"  [!] {text}\n", "warning")

    def append_error(self, text):
        self.append(f"  [-] {text}\n", "error")

    def append_info(self, text):
        self.append(f"  [*] {text}\n", "info")

    def set_readonly(self):
        self.config(state="disabled")


class StatusBar(tk.Frame):
    """A status bar for the bottom of the application."""

    def __init__(self, parent, **kwargs):
        kwargs.setdefault("bg", COLORS["bg_light"])
        kwargs.setdefault("height", 28)
        super().__init__(parent, **kwargs)
        self.pack_propagate(False)

        self._status_label = tk.Label(
            self,
            text="\u25cf Ready",
            font=FONTS["body_small"],
            fg=COLORS["accent_green"],
            bg=COLORS["bg_light"],
            padx=10,
        )
        self._status_label.pack(side="left")

        self._info_label = tk.Label(
            self,
            text="OSINT GUI v1.0.0",
            font=FONTS["body_small"],
            fg=COLORS["text_muted"],
            bg=COLORS["bg_light"],
            padx=10,
        )
        self._info_label.pack(side="right")

    def set_status(self, text, color=None):
        color = color or COLORS["text_secondary"]
        self._status_label.config(text=text, fg=color)

    def set_ready(self):
        self.set_status("\u25cf Ready", COLORS["accent_green"])

    def set_running(self, msg="Running..."):
        self.set_status(f"\u25cf {msg}", COLORS["accent_yellow"])

    def set_complete(self, msg="Complete"):
        self.set_status(f"\u25cf {msg}", COLORS["accent_blue"])

    def set_error(self, msg="Error"):
        self.set_status(f"\u25cf {msg}", COLORS["accent_red"])


class ModuleTab(StyledFrame):
    """Base class for module tabs with common layout."""

    def __init__(self, parent, title, description, **kwargs):
        super().__init__(parent, **kwargs)

        self._results = []

        # Header area
        header = StyledFrame(self)
        header.pack(fill="x", padx=15, pady=(15, 5))

        tk.Label(
            header,
            text=title,
            font=FONTS["heading"],
            fg=COLORS["accent_cyan"],
            bg=COLORS["bg_dark"],
        ).pack(anchor="w")

        tk.Label(
            header,
            text=description,
            font=FONTS["body_small"],
            fg=COLORS["text_muted"],
            bg=COLORS["bg_dark"],
        ).pack(anchor="w", pady=(2, 0))

        # Separator
        tk.Frame(self, bg=COLORS["border"], height=1).pack(fill="x", padx=15, pady=8)

        # Input area
        self.input_frame = StyledFrame(self)
        self.input_frame.pack(fill="x", padx=15, pady=(0, 5))

        # Results area
        results_frame = StyledFrame(self)
        results_frame.pack(fill="both", expand=True, padx=15, pady=(0, 10))

        self.result_text = ResultText(results_frame)
        scrollbar = tk.Scrollbar(
            results_frame,
            command=self.result_text.yview,
            bg=COLORS["scrollbar_bg"],
            troughcolor=COLORS["bg_dark"],
            activebackground=COLORS["scrollbar_fg"],
        )
        self.result_text.config(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.result_text.pack(fill="both", expand=True)

    def get_results_data(self):
        """Return collected results for export."""
        return self._results

    def store_result(self, data):
        """Store a result dict for later export."""
        self._results.append(data)
