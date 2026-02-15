"""
Email intelligence core logic (no GUI dependencies).
"""

import hashlib
import json
import re
import socket
import urllib.request
import urllib.error


def validate_email(email):
    """Validate email format and extract components."""
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(pattern, email):
        return None

    local, domain = email.rsplit("@", 1)
    return {
        "email": email,
        "local_part": local,
        "domain": domain,
        "tld": domain.rsplit(".", 1)[-1],
    }


def check_mx_records(domain):
    """Resolve MX records for the email domain via DNS-over-HTTPS."""
    try:
        url = f"https://cloudflare-dns.com/dns-query?name={domain}&type=MX"
        req = urllib.request.Request(url, headers={"Accept": "application/dns-json"})
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode())
            if "Answer" in data:
                return sorted(ans.get("data", "") for ans in data["Answer"])
    except Exception:
        pass
    return []


def check_domain_a_record(domain):
    """Resolve A records for the domain."""
    try:
        ips = socket.getaddrinfo(domain, None, socket.AF_INET, socket.SOCK_STREAM)
        return list({addr[4][0] for addr in ips})
    except socket.gaierror:
        return []


def get_gravatar_info(email):
    """Check Gravatar for profile info."""
    email_hash = hashlib.md5(email.lower().strip().encode()).hexdigest()
    profile_url = f"https://en.gravatar.com/{email_hash}.json"
    avatar_url = f"https://www.gravatar.com/avatar/{email_hash}?d=404"

    info = {"hash": email_hash, "profile_url": profile_url, "has_avatar": False, "profile": None}

    try:
        req = urllib.request.Request(avatar_url, method="HEAD")
        with urllib.request.urlopen(req, timeout=5) as resp:
            info["has_avatar"] = resp.getcode() == 200
    except Exception:
        info["has_avatar"] = False

    try:
        req = urllib.request.Request(profile_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode())
            if "entry" in data and data["entry"]:
                entry = data["entry"][0]
                info["profile"] = {
                    "display_name": entry.get("displayName", ""),
                    "about": entry.get("aboutMe", ""),
                    "location": entry.get("currentLocation", ""),
                    "urls": [u.get("value", "") for u in entry.get("urls", [])],
                    "accounts": [
                        {"service": a.get("shortname", ""), "url": a.get("url", "")}
                        for a in entry.get("accounts", [])
                    ],
                }
    except Exception:
        pass

    return info


def identify_email_provider(mx_records, domain):
    """Identify the email provider from MX records."""
    providers = {
        "google": "Google Workspace / Gmail",
        "outlook": "Microsoft 365 / Outlook",
        "protonmail": "ProtonMail",
        "zoho": "Zoho Mail",
        "yahoodns": "Yahoo Mail",
        "mimecast": "Mimecast",
        "barracuda": "Barracuda",
        "pphosted": "Proofpoint",
        "messagelabs": "Symantec/Broadcom",
        "mailgun": "Mailgun",
        "sendgrid": "SendGrid",
        "amazonses": "Amazon SES",
        "icloud": "Apple iCloud",
        "fastmail": "FastMail",
        "tutanota": "Tutanota",
    }

    mx_str = " ".join(mx_records).lower()
    for key, name in providers.items():
        if key in mx_str:
            return name

    free_providers = {
        "gmail.com": "Gmail (Free)",
        "yahoo.com": "Yahoo Mail",
        "outlook.com": "Outlook.com",
        "hotmail.com": "Outlook.com (Hotmail)",
        "protonmail.com": "ProtonMail",
        "proton.me": "Proton Mail",
        "icloud.com": "Apple iCloud Mail",
        "aol.com": "AOL Mail",
        "mail.com": "Mail.com",
        "zoho.com": "Zoho Mail",
        "tutanota.com": "Tutanota",
        "fastmail.com": "FastMail",
        "yandex.com": "Yandex Mail",
    }

    if domain.lower() in free_providers:
        return free_providers[domain.lower()]

    return "Unknown / Self-hosted"
