"""
IP geolocation core logic (no GUI dependencies).
"""

import json
import re
import socket
import urllib.request
import urllib.error


def resolve_to_ip(target):
    """Resolve a hostname to IP, or validate an IP address."""
    try:
        socket.inet_aton(target)
        return target
    except socket.error:
        pass

    try:
        socket.inet_pton(socket.AF_INET6, target)
        return target
    except socket.error:
        pass

    target = re.sub(r"^https?://", "", target).split("/")[0].strip()
    try:
        return socket.gethostbyname(target)
    except socket.gaierror:
        return None


def geolocate_ip(ip):
    """Get geolocation data for an IP address using ip-api.com."""
    results = {"ip": ip, "geo": None, "error": None}

    try:
        url = (
            f"http://ip-api.com/json/{ip}?fields=status,message,continent,continentCode,"
            "country,countryCode,region,regionName,city,district,zip,lat,lon,timezone,"
            "offset,currency,isp,org,as,asname,reverse,mobile,proxy,hosting,query"
        )
        req = urllib.request.Request(url, headers={"User-Agent": "OSINT-GUI/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode())
            if data.get("status") == "success":
                results["geo"] = data
            else:
                results["error"] = data.get("message", "Unknown error")
    except Exception as e:
        results["error"] = str(e)

    return results


def get_rdns(ip):
    """Get reverse DNS for an IP."""
    try:
        hostname, _, _ = socket.gethostbyaddr(ip)
        return hostname
    except (socket.herror, socket.gaierror):
        return None


def get_my_ip():
    """Get the current public IP address."""
    services = [
        "https://api.ipify.org?format=json",
        "https://httpbin.org/ip",
        "https://ifconfig.me/ip",
    ]
    for url in services:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "OSINT-GUI/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                text = resp.read().decode().strip()
                try:
                    data = json.loads(text)
                    return data.get("ip") or data.get("origin", "").split(",")[0].strip()
                except json.JSONDecodeError:
                    return text.strip()
        except Exception:
            continue
    return None
