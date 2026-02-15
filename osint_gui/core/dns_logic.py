"""
DNS & WHOIS core logic (no GUI dependencies).
"""

import json
import re
import socket
import urllib.request


def resolve_dns(domain):
    """Resolve domain to IP addresses and gather DNS info."""
    results = {"domain": domain, "records": {}}

    # A records
    try:
        ips = socket.getaddrinfo(domain, None, socket.AF_INET, socket.SOCK_STREAM)
        a_records = list({addr[4][0] for addr in ips})
        results["records"]["A"] = a_records
    except socket.gaierror:
        results["records"]["A"] = []

    # AAAA records
    try:
        ips6 = socket.getaddrinfo(domain, None, socket.AF_INET6, socket.SOCK_STREAM)
        aaaa_records = list({addr[4][0] for addr in ips6})
        results["records"]["AAAA"] = aaaa_records
    except socket.gaierror:
        results["records"]["AAAA"] = []

    # Reverse DNS for each A record
    reverse_map = {}
    for ip in results["records"].get("A", []):
        try:
            hostname, _, _ = socket.gethostbyaddr(ip)
            reverse_map[ip] = hostname
        except (socket.herror, socket.gaierror):
            reverse_map[ip] = "No PTR record"
    results["reverse_dns"] = reverse_map

    # Additional record types via DNS-over-HTTPS (Cloudflare)
    for rtype in ["MX", "NS", "TXT", "CNAME", "SOA"]:
        try:
            url = f"https://cloudflare-dns.com/dns-query?name={domain}&type={rtype}"
            req = urllib.request.Request(url, headers={"Accept": "application/dns-json"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                data = json.loads(resp.read().decode())
                if "Answer" in data:
                    records = [ans.get("data", "") for ans in data["Answer"]]
                    results["records"][rtype] = records
                else:
                    results["records"][rtype] = []
        except Exception:
            results["records"][rtype] = []

    return results


def whois_lookup(domain):
    """Perform a WHOIS lookup using whois servers."""
    results = {"domain": domain, "raw": "", "parsed": {}}

    tld = domain.rsplit(".", 1)[-1].lower()
    whois_servers = {
        "com": "whois.verisign-grs.com",
        "net": "whois.verisign-grs.com",
        "org": "whois.pir.org",
        "io": "whois.nic.io",
        "info": "whois.afilias.net",
        "dev": "whois.nic.google",
        "app": "whois.nic.google",
        "xyz": "whois.nic.xyz",
        "me": "whois.nic.me",
        "co": "whois.nic.co",
    }

    server = whois_servers.get(tld, f"whois.nic.{tld}")

    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(10)
        sock.connect((server, 43))
        sock.send((domain + "\r\n").encode())

        response = b""
        while True:
            chunk = sock.recv(4096)
            if not chunk:
                break
            response += chunk
        sock.close()

        raw = response.decode("utf-8", errors="replace")
        results["raw"] = raw

        field_patterns = {
            "Registrar": r"Registrar:\s*(.+)",
            "Creation Date": r"Creat(?:ion|ed)\s*Date:\s*(.+)",
            "Expiration Date": r"Expir(?:ation|y)\s*Date:\s*(.+)",
            "Updated Date": r"Updated?\s*Date:\s*(.+)",
            "Name Servers": r"Name\s*Server:\s*(.+)",
            "Status": r"Status:\s*(.+)",
            "Registrant Organization": r"Registrant\s*Organi[sz]ation:\s*(.+)",
            "Registrant Country": r"Registrant\s*Country:\s*(.+)",
            "DNSSEC": r"DNSSEC:\s*(.+)",
        }

        for field, pattern in field_patterns.items():
            matches = re.findall(pattern, raw, re.IGNORECASE)
            if matches:
                if field in ("Name Servers", "Status"):
                    results["parsed"][field] = [m.strip() for m in matches]
                else:
                    results["parsed"][field] = matches[0].strip()

    except Exception as e:
        results["error"] = str(e)

    return results
