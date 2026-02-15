"""
Subdomain enumeration core logic (no GUI dependencies).
"""

import json
import socket
import urllib.request
import urllib.error


COMMON_SUBDOMAINS = [
    "www", "mail", "ftp", "smtp", "pop", "imap", "webmail", "email",
    "ns1", "ns2", "ns3", "dns", "dns1", "dns2",
    "api", "api2", "dev", "staging", "stage", "test", "testing",
    "beta", "alpha", "demo", "sandbox",
    "admin", "administrator", "panel", "portal", "dashboard",
    "app", "apps", "application", "mobile", "m",
    "cdn", "static", "assets", "media", "img", "images", "files",
    "blog", "news", "forum", "community", "support", "help", "docs",
    "shop", "store", "checkout", "pay", "payment", "billing",
    "vpn", "remote", "gateway", "proxy", "firewall",
    "db", "database", "mysql", "postgres", "mongo", "redis", "cache",
    "git", "gitlab", "github", "bitbucket", "svn", "repo",
    "jenkins", "ci", "cd", "build", "deploy", "release",
    "monitor", "monitoring", "grafana", "prometheus", "kibana", "elastic",
    "log", "logs", "syslog", "audit",
    "backup", "backups", "bak", "archive",
    "auth", "sso", "login", "oauth", "identity", "id",
    "search", "solr", "elasticsearch",
    "queue", "rabbitmq", "kafka", "mq",
    "cloud", "aws", "azure", "gcp",
    "web", "web1", "web2", "server", "server1", "server2",
    "host", "node", "node1", "node2",
    "internal", "intranet", "private", "corp", "corporate",
    "exchange", "owa", "autodiscover", "lyncdiscover",
    "status", "health", "uptime",
    "old", "new", "legacy", "v2", "v3",
    "ws", "wss", "socket", "websocket",
    "graphql", "rest", "rpc",
    "crm", "erp", "hr", "jira", "confluence", "wiki",
    "s3", "storage", "bucket",
    "mx", "mx1", "mx2", "relay", "smtp2",
]


def resolve_subdomain(subdomain, domain):
    """Try to resolve a subdomain."""
    fqdn = f"{subdomain}.{domain}"
    try:
        ips = socket.getaddrinfo(fqdn, None, socket.AF_INET, socket.SOCK_STREAM)
        ip_list = list({addr[4][0] for addr in ips})
        return (fqdn, ip_list)
    except socket.gaierror:
        return None


def query_crt_sh(domain):
    """Query crt.sh certificate transparency logs."""
    results = []
    try:
        url = f"https://crt.sh/?q=%.{domain}&output=json"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (OSINT-GUI)"})
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode())
            seen = set()
            for entry in data:
                name = entry.get("name_value", "")
                for sub in name.split("\n"):
                    sub = sub.strip().lower()
                    if sub and sub.endswith(f".{domain}") and sub not in seen:
                        if "*" not in sub:
                            seen.add(sub)
                            results.append(sub)
    except Exception:
        pass
    return sorted(results)
