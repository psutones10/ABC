"""
IP Geolocation Module (GUI).
"""

import threading
import tkinter as tk

from osint_gui.theme import COLORS, FONTS
from osint_gui.widgets import ModuleTab, StyledEntry, StyledButton, StyledFrame
from osint_gui.core.ip_logic import resolve_to_ip, geolocate_ip, get_rdns, get_my_ip


class IPGeoModule(ModuleTab):
    """IP Geolocation module."""

    def __init__(self, parent):
        super().__init__(
            parent,
            title="\U0001f30d IP Geolocation",
            description="Geolocate IP addresses or domains. Get location, ISP, organization, and network details.",
        )
        self._build_ui()

    def _build_ui(self):
        row = StyledFrame(self.input_frame)
        row.pack(fill="x", pady=5)

        tk.Label(
            row, text="IP / Domain:", font=FONTS["body"], fg=COLORS["text_secondary"], bg=COLORS["bg_dark"]
        ).pack(side="left", padx=(0, 8))

        self.ip_entry = StyledEntry(row, placeholder="8.8.8.8 or example.com", width=35)
        self.ip_entry.pack(side="left", padx=(0, 8), ipady=3)
        self.ip_entry.bind("<Return>", lambda e: self._run_lookup())

        StyledButton(row, text="\U0001f30d Geolocate", command=self._run_lookup).pack(side="left", padx=2)
        StyledButton(
            row, text="\U0001f3e0 My IP", command=self._lookup_my_ip, color=COLORS["accent_purple"]
        ).pack(side="left", padx=2)

    def _run_lookup(self):
        target = self.ip_entry.get_value()
        if not target:
            self.result_text.clear()
            self.result_text.append_error("Please enter an IP address or domain.")
            return

        self.result_text.clear()
        self.result_text.append_info(f"Geolocating {target}...")
        threading.Thread(target=self._lookup_worker, args=(target,), daemon=True).start()

    def _lookup_my_ip(self):
        self.result_text.clear()
        self.result_text.append_info("Detecting your public IP address...")
        threading.Thread(target=self._my_ip_worker, daemon=True).start()

    def _my_ip_worker(self):
        ip = get_my_ip()
        if ip:
            self.ip_entry.after(0, self._set_and_lookup, ip)
        else:
            self.result_text.after(0, self.result_text.append_error, "Could not detect public IP.")

    def _set_and_lookup(self, ip):
        self.ip_entry.delete(0, tk.END)
        self.ip_entry.config(fg=COLORS["text_primary"])
        self.ip_entry._has_placeholder = False
        self.ip_entry.insert(0, ip)
        self._run_lookup()

    def _lookup_worker(self, target):
        ip = resolve_to_ip(target)
        if not ip:
            self.result_text.after(
                0, self.result_text.append_error, f"Could not resolve: {target}"
            )
            return

        results = geolocate_ip(ip)
        rdns = get_rdns(ip)
        results["rdns"] = rdns
        results["original_target"] = target

        self.result_text.after(0, self._display_results, results)

    def _display_results(self, results):
        self.result_text.clear()

        if results.get("error"):
            self.result_text.append_header("IP Geolocation")
            self.result_text.append_error(results["error"])
            return

        geo = results["geo"]
        self.result_text.append_header(f"IP Geolocation: {results['ip']}")

        self.result_text.append("  [Location]\n", "highlight")
        self.result_text.append_kv("    IP Address", geo.get("query", results["ip"]))
        if results.get("original_target") != results["ip"]:
            self.result_text.append_kv("    Hostname", results["original_target"])
        if results.get("rdns"):
            self.result_text.append_kv("    Reverse DNS", results["rdns"])

        country = geo.get("country", "Unknown")
        country_code = geo.get("countryCode", "")
        self.result_text.append_kv("    Country", f"{country} ({country_code})")
        self.result_text.append_kv("    Region", f"{geo.get('regionName', '')} ({geo.get('region', '')})")
        self.result_text.append_kv("    City", geo.get("city", "Unknown"))
        if geo.get("district"):
            self.result_text.append_kv("    District", geo["district"])
        if geo.get("zip"):
            self.result_text.append_kv("    ZIP Code", geo["zip"])
        self.result_text.append_kv("    Continent", f"{geo.get('continent', '')} ({geo.get('continentCode', '')})")
        self.result_text.append("\n")

        self.result_text.append("  [Coordinates]\n", "highlight")
        lat = geo.get("lat", 0)
        lon = geo.get("lon", 0)
        self.result_text.append_kv("    Latitude", str(lat))
        self.result_text.append_kv("    Longitude", str(lon))
        self.result_text.append_kv(
            "    Map Link", f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=12/{lat}/{lon}"
        )
        self.result_text.append("\n")

        self.result_text.append("  [Network]\n", "highlight")
        self.result_text.append_kv("    ISP", geo.get("isp", "Unknown"))
        self.result_text.append_kv("    Organization", geo.get("org", "Unknown"))
        self.result_text.append_kv("    AS Number", geo.get("as", "Unknown"))
        self.result_text.append_kv("    AS Name", geo.get("asname", "Unknown"))
        self.result_text.append("\n")

        self.result_text.append("  [Timezone & Currency]\n", "highlight")
        self.result_text.append_kv("    Timezone", geo.get("timezone", "Unknown"))
        offset = geo.get("offset", 0)
        hours = offset // 3600
        self.result_text.append_kv("    UTC Offset", f"{hours:+d}:00")
        self.result_text.append_kv("    Currency", geo.get("currency", "Unknown"))
        self.result_text.append("\n")

        self.result_text.append("  [Flags]\n", "highlight")
        self.result_text.append_kv("    Mobile", "Yes" if geo.get("mobile") else "No")
        self.result_text.append_kv("    Proxy/VPN", "Yes" if geo.get("proxy") else "No")
        self.result_text.append_kv("    Hosting/DC", "Yes" if geo.get("hosting") else "No")

        self.store_result({"type": "ip_geo", "data": results})
