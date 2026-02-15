"""
Dark theme configuration for the OSINT GUI.
"""

# Color palette - dark cyber theme
COLORS = {
    "bg_dark": "#0a0e17",
    "bg_medium": "#111827",
    "bg_light": "#1f2937",
    "bg_input": "#162032",
    "accent_blue": "#3b82f6",
    "accent_cyan": "#06b6d4",
    "accent_green": "#10b981",
    "accent_red": "#ef4444",
    "accent_yellow": "#f59e0b",
    "accent_purple": "#8b5cf6",
    "accent_orange": "#f97316",
    "text_primary": "#f1f5f9",
    "text_secondary": "#94a3b8",
    "text_muted": "#64748b",
    "border": "#1e3a5f",
    "border_light": "#2d4a6f",
    "highlight": "#1e3a5f",
    "scrollbar_bg": "#111827",
    "scrollbar_fg": "#374151",
    "tab_active": "#1e3a5f",
    "tab_inactive": "#111827",
    "success": "#10b981",
    "warning": "#f59e0b",
    "error": "#ef4444",
    "info": "#3b82f6",
}

# Font configuration
FONTS = {
    "heading": ("Segoe UI", 14, "bold"),
    "subheading": ("Segoe UI", 11, "bold"),
    "body": ("Segoe UI", 10),
    "body_small": ("Segoe UI", 9),
    "mono": ("Consolas", 10),
    "mono_small": ("Consolas", 9),
    "mono_large": ("Consolas", 11),
    "title": ("Segoe UI", 18, "bold"),
    "button": ("Segoe UI", 10, "bold"),
}

# Module icons (Unicode)
MODULE_ICONS = {
    "dns": "\u26c1",
    "username": "\U0001f464",
    "email": "\u2709",
    "ip_geo": "\U0001f30d",
    "subdomain": "\U0001f578",
    "hash": "#",
    "headers": "\U0001f4e1",
    "export": "\U0001f4be",
}

# Status indicators
STATUS = {
    "ready": ("\u25cf Ready", COLORS["accent_green"]),
    "running": ("\u25cf Running...", COLORS["accent_yellow"]),
    "complete": ("\u25cf Complete", COLORS["accent_blue"]),
    "error": ("\u25cf Error", COLORS["accent_red"]),
}
