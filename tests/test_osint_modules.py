"""
Tests for OSINT GUI core logic modules (no GUI dependencies).
"""

import hashlib
import pytest


class TestHashModule:
    """Tests for the hash lookup module functions."""

    def test_identify_md5(self):
        from osint_gui.core.hash_logic import identify_hash
        md5_hash = "d41d8cd98f00b204e9800998ecf8427e"
        types = identify_hash(md5_hash)
        assert "MD5" in types

    def test_identify_sha1(self):
        from osint_gui.core.hash_logic import identify_hash
        sha1_hash = "da39a3ee5e6b4b0d3255bfef95601890afd80709"
        types = identify_hash(sha1_hash)
        assert "SHA-1" in types

    def test_identify_sha256(self):
        from osint_gui.core.hash_logic import identify_hash
        sha256_hash = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        types = identify_hash(sha256_hash)
        assert "SHA-256" in types

    def test_identify_sha512(self):
        from osint_gui.core.hash_logic import identify_hash
        sha512_hash = hashlib.sha512(b"test").hexdigest()
        types = identify_hash(sha512_hash)
        assert "SHA-512" in types

    def test_identify_bcrypt(self):
        from osint_gui.core.hash_logic import identify_hash
        bcrypt_hash = "$2b$12$EixZaYVK1fsbw1ZfbX3OXePaWxn96p36WQoeG6Lruj3vjPGga31lW"
        types = identify_hash(bcrypt_hash)
        assert "bcrypt" in types

    def test_identify_unknown(self):
        from osint_gui.core.hash_logic import identify_hash
        types = identify_hash("not-a-hash!!!")
        assert "Unknown" in types

    def test_generate_hashes(self):
        from osint_gui.core.hash_logic import generate_hashes
        hashes = generate_hashes("hello")
        assert "MD5" in hashes
        assert "SHA-1" in hashes
        assert "SHA-256" in hashes
        assert "SHA-512" in hashes
        assert "CRC32" in hashes
        assert hashes["MD5"] == hashlib.md5(b"hello").hexdigest()
        assert hashes["SHA-256"] == hashlib.sha256(b"hello").hexdigest()

    def test_generate_empty_string(self):
        from osint_gui.core.hash_logic import generate_hashes
        hashes = generate_hashes("")
        assert hashes["MD5"] == "d41d8cd98f00b204e9800998ecf8427e"

    def test_analyze_hash(self):
        from osint_gui.core.hash_logic import analyze_hash
        analysis = analyze_hash("d41d8cd98f00b204e9800998ecf8427e")
        assert analysis["length"] == 32
        assert "hexadecimal" in analysis["charset"]
        assert analysis["entropy"] > 0
        assert "MD5" in analysis["possible_types"]


class TestEmailModule:
    """Tests for the email intelligence module functions."""

    def test_validate_valid_email(self):
        from osint_gui.core.email_logic import validate_email
        result = validate_email("user@example.com")
        assert result is not None
        assert result["local_part"] == "user"
        assert result["domain"] == "example.com"
        assert result["tld"] == "com"

    def test_validate_invalid_email(self):
        from osint_gui.core.email_logic import validate_email
        assert validate_email("not-an-email") is None
        assert validate_email("@missing.com") is None
        assert validate_email("missing@") is None
        assert validate_email("") is None

    def test_validate_complex_email(self):
        from osint_gui.core.email_logic import validate_email
        result = validate_email("user.name+tag@sub.domain.org")
        assert result is not None
        assert result["local_part"] == "user.name+tag"
        assert result["domain"] == "sub.domain.org"
        assert result["tld"] == "org"

    def test_identify_provider_google(self):
        from osint_gui.core.email_logic import identify_email_provider
        mx = ["10 alt1.aspmx.l.google.com.", "1 aspmx.l.google.com."]
        result = identify_email_provider(mx, "example.com")
        assert "Google" in result

    def test_identify_provider_microsoft(self):
        from osint_gui.core.email_logic import identify_email_provider
        mx = ["10 mail.protection.outlook.com."]
        result = identify_email_provider(mx, "example.com")
        assert "Microsoft" in result

    def test_identify_provider_gmail(self):
        from osint_gui.core.email_logic import identify_email_provider
        result = identify_email_provider([], "gmail.com")
        assert "Gmail" in result

    def test_identify_provider_unknown(self):
        from osint_gui.core.email_logic import identify_email_provider
        result = identify_email_provider(["10 mail.custom.server."], "mycompany.com")
        assert "Unknown" in result or "Self-hosted" in result

    def test_gravatar_hash(self):
        email = "test@example.com"
        expected = hashlib.md5(email.lower().strip().encode()).hexdigest()
        assert len(expected) == 32


class TestDNSModule:
    """Tests for DNS module helper logic."""

    def test_dns_module_imports(self):
        from osint_gui.core.dns_logic import resolve_dns, whois_lookup
        assert callable(resolve_dns)
        assert callable(whois_lookup)


class TestIPGeoModule:
    """Tests for IP geolocation module functions."""

    def test_resolve_valid_ip(self):
        from osint_gui.core.ip_logic import resolve_to_ip
        assert resolve_to_ip("8.8.8.8") == "8.8.8.8"

    def test_resolve_invalid(self):
        from osint_gui.core.ip_logic import resolve_to_ip
        result = resolve_to_ip("this-does-not-exist-at-all.invalid")
        assert result is None

    def test_resolve_strips_protocol(self):
        from osint_gui.core.ip_logic import resolve_to_ip
        result = resolve_to_ip("https://127.0.0.1/path")
        assert result == "127.0.0.1"


class TestSubdomainModule:
    """Tests for subdomain enumeration module."""

    def test_common_subdomains_list(self):
        from osint_gui.core.subdomain_logic import COMMON_SUBDOMAINS
        assert len(COMMON_SUBDOMAINS) > 50
        assert "www" in COMMON_SUBDOMAINS
        assert "mail" in COMMON_SUBDOMAINS
        assert "api" in COMMON_SUBDOMAINS
        assert "admin" in COMMON_SUBDOMAINS

    def test_resolve_subdomain_function(self):
        from osint_gui.core.subdomain_logic import resolve_subdomain
        assert callable(resolve_subdomain)


class TestHTTPHeadersModule:
    """Tests for HTTP headers analysis functions."""

    def test_check_security_headers_all_present(self):
        from osint_gui.core.headers_logic import check_security_headers
        headers = {
            "Strict-Transport-Security": "max-age=31536000",
            "Content-Security-Policy": "default-src 'self'",
            "X-Frame-Options": "DENY",
            "X-Content-Type-Options": "nosniff",
            "X-XSS-Protection": "1; mode=block",
            "Referrer-Policy": "no-referrer",
            "Permissions-Policy": "camera=()",
            "Cross-Origin-Opener-Policy": "same-origin",
            "Cross-Origin-Resource-Policy": "same-origin",
            "Cross-Origin-Embedder-Policy": "require-corp",
        }
        present, missing = check_security_headers(headers)
        assert len(present) == 10
        assert len(missing) == 0

    def test_check_security_headers_none_present(self):
        from osint_gui.core.headers_logic import check_security_headers
        present, missing = check_security_headers({})
        assert len(present) == 0
        assert len(missing) == 10

    def test_detect_technologies_nginx(self):
        from osint_gui.core.headers_logic import detect_technologies
        headers = {"Server": "nginx/1.21.0"}
        techs = detect_technologies(headers)
        assert any("Nginx" in t[0] for t in techs)

    def test_detect_technologies_express(self):
        from osint_gui.core.headers_logic import detect_technologies
        headers = {"X-Powered-By": "Express"}
        techs = detect_technologies(headers)
        assert any("Express" in t[0] for t in techs)

    def test_check_info_leaks(self):
        from osint_gui.core.headers_logic import check_info_leaks
        headers = {
            "Server": "Apache/2.4.51",
            "X-Powered-By": "PHP/8.1.0",
            "X-AspNet-Version": "4.0.30319",
        }
        leaks = check_info_leaks(headers)
        assert len(leaks) == 3

    def test_check_no_info_leaks(self):
        from osint_gui.core.headers_logic import check_info_leaks
        leaks = check_info_leaks({"Content-Type": "text/html"})
        assert len(leaks) == 0


class TestTheme:
    """Tests for theme configuration."""

    def test_colors_defined(self):
        from osint_gui.theme import COLORS
        assert "bg_dark" in COLORS
        assert "accent_blue" in COLORS
        assert "text_primary" in COLORS
        assert len(COLORS) > 10

    def test_fonts_defined(self):
        from osint_gui.theme import FONTS
        assert "heading" in FONTS
        assert "body" in FONTS
        assert "mono" in FONTS

    def test_module_icons_defined(self):
        from osint_gui.theme import MODULE_ICONS
        assert "dns" in MODULE_ICONS
        assert "username" in MODULE_ICONS
        assert "email" in MODULE_ICONS


class TestUsernameModule:
    """Tests for username recon module."""

    def test_platforms_defined(self):
        from osint_gui.core.username_logic import PLATFORMS
        assert len(PLATFORMS) > 20
        names = [p[0] for p in PLATFORMS]
        assert "GitHub" in names
        assert "Reddit" in names

    def test_check_platform_function(self):
        from osint_gui.core.username_logic import check_platform
        assert callable(check_platform)
