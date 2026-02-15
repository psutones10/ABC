"""
Username reconnaissance core logic (no GUI dependencies).
"""

import urllib.request
import urllib.error


# Platform definitions: (name, URL template, method)
PLATFORMS = [
    ("GitHub", "https://github.com/{}", "status"),
    ("Twitter/X", "https://x.com/{}", "status"),
    ("Instagram", "https://www.instagram.com/{}/", "status"),
    ("Reddit", "https://www.reddit.com/user/{}/about.json", "status"),
    ("LinkedIn", "https://www.linkedin.com/in/{}", "status"),
    ("YouTube", "https://www.youtube.com/@{}", "status"),
    ("TikTok", "https://www.tiktok.com/@{}", "status"),
    ("Pinterest", "https://www.pinterest.com/{}/", "status"),
    ("Twitch", "https://www.twitch.tv/{}", "status"),
    ("Steam", "https://steamcommunity.com/id/{}", "status"),
    ("Medium", "https://medium.com/@{}", "status"),
    ("DeviantArt", "https://www.deviantart.com/{}", "status"),
    ("Flickr", "https://www.flickr.com/people/{}", "status"),
    ("GitLab", "https://gitlab.com/{}", "status"),
    ("Bitbucket", "https://bitbucket.org/{}/", "status"),
    ("HackerNews", "https://hacker-news.firebaseio.com/v0/user/{}.json", "status"),
    ("Keybase", "https://keybase.io/{}", "status"),
    ("Pastebin", "https://pastebin.com/u/{}", "status"),
    ("Docker Hub", "https://hub.docker.com/u/{}", "status"),
    ("npm", "https://www.npmjs.com/~{}", "status"),
    ("PyPI", "https://pypi.org/user/{}/", "status"),
    ("Gravatar", "https://en.gravatar.com/{}", "status"),
    ("About.me", "https://about.me/{}", "status"),
    ("SlideShare", "https://www.slideshare.net/{}", "status"),
    ("Kaggle", "https://www.kaggle.com/{}", "status"),
    ("Replit", "https://replit.com/@{}", "status"),
    ("CodePen", "https://codepen.io/{}", "status"),
    ("Dribbble", "https://dribbble.com/{}", "status"),
    ("Behance", "https://www.behance.net/{}", "status"),
    ("SoundCloud", "https://soundcloud.com/{}", "status"),
    ("Spotify", "https://open.spotify.com/user/{}", "status"),
    ("VK", "https://vk.com/{}", "status"),
    ("Telegram", "https://t.me/{}", "status"),
]


def check_platform(platform_name, url_template, username, method):
    """Check a single platform for the username."""
    url = url_template.format(username)
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
                "Accept-Language": "en-US,en;q=0.5",
            },
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            status = response.getcode()
            if method == "status" and status == 200:
                return (platform_name, "FOUND", url, status)
            return (platform_name, "NOT_FOUND", url, status)
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return (platform_name, "NOT_FOUND", url, 404)
        elif e.code == 403:
            return (platform_name, "BLOCKED", url, 403)
        elif e.code == 429:
            return (platform_name, "RATE_LIMITED", url, 429)
        return (platform_name, "ERROR", url, e.code)
    except urllib.error.URLError:
        return (platform_name, "CONN_ERROR", url, 0)
    except Exception:
        return (platform_name, "ERROR", url, 0)
