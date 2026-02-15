"""
HTTP header analysis core logic (no GUI dependencies).
"""

import json
import re
import socket
import ssl
import urllib.request
import urllib.error


SECURITY_HEADERS = {
    "Strict-Transport-Security": {
        "description": "Enforces HTTPS connections (HSTS)",
        "severity": "high",
    },
    "Content-Security-Policy": {
        "description": "Controls resource loading to prevent XSS",
        "severity": "high",
    },
    "X-Frame-Options": {
        "description": "Prevents clickjacking attacks",
        "severity": "medium",
    },
    "X-Content-Type-Options": {
        "description": "Prevents MIME type sniffing",
        "severity": "medium",
    },
    "X-XSS-Protection": {
        "description": "Browser XSS filter (legacy)",
        "severity": "low",
    },
    "Referrer-Policy": {
        "description": "Controls referrer information in requests",
        "severity": "medium",
    },
    "Permissions-Policy": {
        "description": "Controls browser features/APIs access",
        "severity": "medium",
    },
    "Cross-Origin-Opener-Policy": {
        "description": "Isolates browsing context",
        "severity": "low",
    },
    "Cross-Origin-Resource-Policy": {
        "description": "Controls cross-origin resource sharing",
        "severity": "low",
    },
    "Cross-Origin-Embedder-Policy": {
        "description": "Controls cross-origin embedding",
        "severity": "low",
    },
}

INFO_LEAK_HEADERS = [
    "Server", "X-Powered-By", "X-AspNet-Version", "X-AspNetMvc-Version",
    "X-Generator", "X-Drupal-Cache", "X-Varnish", "X-Runtime", "X-Version",
    "X-Debug", "X-Backend-Server", "Via",
]

TECH_FINGERPRINTS = {
    "Server": {
        "nginx": "Nginx",
        "apache": "Apache HTTP Server",
        "cloudflare": "Cloudflare",
        "microsoft-iis": "Microsoft IIS",
        "litespeed": "LiteSpeed",
        "openresty": "OpenResty (Nginx)",
        "gunicorn": "Gunicorn (Python)",
        "caddy": "Caddy",
        "envoy": "Envoy Proxy",
    },
    "X-Powered-By": {
        "php": "PHP",
        "asp.net": "ASP.NET",
        "express": "Express.js (Node.js)",
        "next.js": "Next.js",
        "flask": "Flask (Python)",
        "django": "Django (Python)",
        "ruby": "Ruby",
        "java": "Java",
        "jsp": "JSP/Java",
        "perl": "Perl",
    },
}


def fetch_headers(url):
    """Fetch HTTP headers from a URL."""
    results = {
        "url": url,
        "headers": {},
        "status_code": None,
        "redirect_chain": [],
        "ssl_info": None,
        "error": None,
    }

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    try:
        class TrackingRedirectHandler(urllib.request.HTTPRedirectHandler):
            def __init__(self):
                self.redirects = []

            def redirect_request(self, req, fp, code, msg, headers, newurl):
                self.redirects.append({"from": req.full_url, "to": newurl, "code": code})
                return super().redirect_request(req, fp, code, msg, headers, newurl)

        tracker = TrackingRedirectHandler()
        opener = urllib.request.build_opener(tracker)

        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )

        with opener.open(req, timeout=10) as response:
            results["status_code"] = response.getcode()
            results["headers"] = dict(response.headers)
            results["final_url"] = response.url
            results["redirect_chain"] = tracker.redirects

    except urllib.error.HTTPError as e:
        results["status_code"] = e.code
        results["headers"] = dict(e.headers) if e.headers else {}
        results["error"] = f"HTTP {e.code}: {e.reason}"
    except urllib.error.URLError as e:
        results["error"] = f"Connection error: {e.reason}"
    except Exception as e:
        results["error"] = str(e)

    if url.startswith("https://"):
        try:
            hostname = url.split("//")[1].split("/")[0].split(":")[0]
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=hostname) as s:
                s.settimeout(5)
                s.connect((hostname, 443))
                cert = s.getpeercert()
                results["ssl_info"] = {
                    "subject": dict(x[0] for x in cert.get("subject", [])),
                    "issuer": dict(x[0] for x in cert.get("issuer", [])),
                    "version": cert.get("version"),
                    "serial": cert.get("serialNumber"),
                    "not_before": cert.get("notBefore"),
                    "not_after": cert.get("notAfter"),
                    "san": [entry[1] for entry in cert.get("subjectAltName", [])],
                }
        except Exception:
            pass

    return results


def detect_technologies(headers):
    """Detect technologies from headers."""
    techs = []
    for header_name, fingerprints in TECH_FINGERPRINTS.items():
        value = headers.get(header_name, "").lower()
        if value:
            for key, tech_name in fingerprints.items():
                if key in value:
                    techs.append((tech_name, f"{header_name}: {headers[header_name]}"))
    return techs


def check_security_headers(headers):
    """Check for presence/absence of security headers."""
    present = []
    missing = []
    header_keys_lower = {k.lower(): k for k in headers}

    for header, info in SECURITY_HEADERS.items():
        if header.lower() in header_keys_lower:
            actual_key = header_keys_lower[header.lower()]
            present.append((header, headers[actual_key], info))
        else:
            missing.append((header, info))

    return present, missing


def check_info_leaks(headers):
    """Check for information leakage headers."""
    leaks = []
    header_keys_lower = {k.lower(): k for k in headers}
    for header in INFO_LEAK_HEADERS:
        if header.lower() in header_keys_lower:
            actual_key = header_keys_lower[header.lower()]
            leaks.append((header, headers[actual_key]))
    return leaks
