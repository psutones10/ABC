"""
Hash Lookup & Generation Module (GUI).
"""

import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.hash_logic import identify_hash, generate_hashes, analyze_hash


class HashLookupModule(ModuleTab):
    """Hash identification and generation module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="# Hash Toolkit",
            description="Identify hash types, generate hashes from text, and analyze hash strings.",
        )
        self._build_ui()

    def _build_ui(self):
        mode_frame = StyledFrame(self.input_frame)
        mode_frame.pack(fill="x", pady=(5, 2))

        self.mode_var = tk.StringVar(value="identify")

        for text, value in [("Identify Hash", "identify"), ("Generate Hashes", "generate")]:
            tk.Radiobutton(
                mode_frame,
                text=text,
                variable=self.mode_var,
                value=value,
                font=FONTS["body"],
                fg=COLORS["text_secondary"],
                bg=COLORS["bg_dark"],
                selectcolor=COLORS["bg_input"],
                activebackground=COLORS["bg_dark"],
                activeforeground=COLORS["accent_cyan"],
                command=self._update_placeholder,
            ).pack(side="left", padx=(0, 15))

        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="Input:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.input_entry = StyledEntry(row, placeholder="Enter hash or text...", width=50)
        self.input_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.input_entry.bind("<Return>", lambda e: self._run())

        StyledButton(row, text="\u25b6 Run", command=self._run).pack(side="left", padx=2)

    def _update_placeholder(self):
        mode = self.mode_var.get()
        self.input_entry.delete(0, tk.END)
        self.input_entry._has_placeholder = False
        if mode == "identify":
            self.input_entry._placeholder = "Enter a hash to identify..."
        else:
            self.input_entry._placeholder = "Enter text to hash..."
        self.input_entry._show_placeholder()

    def _run(self):
        text = self.input_entry.get_value()
        if not text:
            self.result_text.clear()
            self.result_text.append_error("Please enter input text.")
            return

        self.result_text.clear()
        mode = self.mode_var.get()

        if mode == "identify":
            self._identify(text)
        else:
            self._generate(text)

    def _identify(self, hash_str):
        self.result_text.append_header("Hash Identification")

        analysis = analyze_hash(hash_str)

        self.result_text.append("  [Input Hash]\n", "highlight")
        self.result_text.append(f"    {hash_str}\n\n", "mono")

        self.result_text.append("  [Analysis]\n", "highlight")
        self.result_text.append_kv("    Length", str(analysis["length"]))
        self.result_text.append_kv("    Character Set", str(analysis["charset"]))
        self.result_text.append_kv("    Entropy", f"{analysis.get('entropy', 0)} bits/char")
        self.result_text.append("\n")

        self.result_text.append("  [Possible Hash Types]\n", "highlight")
        types = analysis["possible_types"]
        if types and types[0] != "Unknown":
            for t in types:
                self.result_text.append_success(t)

            self.result_text.append("\n")
            self.result_text.append("  [Context]\n", "highlight")
            type_info = {
                "MD5": "128-bit hash. Widely used but cryptographically broken. Common in legacy systems.",
                "SHA-1": "160-bit hash. Deprecated for security. Still used in git commits.",
                "SHA-256": "256-bit hash from SHA-2 family. Widely used in security applications.",
                "SHA-512": "512-bit hash from SHA-2 family. Used in high-security contexts.",
                "SHA3-256": "256-bit hash from SHA-3/Keccak family. Modern alternative to SHA-2.",
                "SHA3-512": "512-bit hash from SHA-3/Keccak family.",
                "bcrypt": "Adaptive password hashing function. Cost factor adjustable.",
                "Argon2": "Memory-hard password hashing. Winner of Password Hashing Competition.",
                "NTLM": "Windows NT LAN Manager hash. Used in Windows authentication.",
                "CRC32": "32-bit checksum. Not cryptographic. Used for error detection.",
            }
            for t in types:
                if t in type_info:
                    self.result_text.append_info(f"{t}: {type_info[t]}")
        else:
            self.result_text.append_warning("Could not identify hash type.")
            self.result_text.append_info("The input may not be a standard hash format.")

        self.store_result({"type": "hash_identify", "data": analysis})

    def _generate(self, text):
        self.result_text.append_header("Hash Generation")

        self.result_text.append("  [Input Text]\n", "highlight")
        display_text = text if len(text) <= 80 else text[:80] + "..."
        self.result_text.append(f"    \"{display_text}\"\n", "value")
        self.result_text.append_kv("    Length", f"{len(text)} characters")
        self.result_text.append("\n")

        hashes = generate_hashes(text)

        self.result_text.append("  [Generated Hashes]\n", "highlight")
        for name, value in hashes.items():
            self.result_text.append(f"    {name:12s} ", "key")
            self.result_text.append(f"{value}\n", "value")

        self.store_result({"type": "hash_generate", "input": text, "hashes": hashes})
