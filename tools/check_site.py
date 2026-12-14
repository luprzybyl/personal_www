#!/usr/bin/env python3
"""Smoke-test produkcji przybyl.it — kontrakty strony, nie tylko kod 200.

Uruchamiaj po deployu:  python3 tools/check_site.py [base_url]
Domyslny base: https://przybyl.it
"""

import re
import sys
import urllib.request
import urllib.error

BASE = sys.argv[1] if len(sys.argv) > 1 else "https://przybyl.it"
UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")

failed = []


def fetch(path, ua=UA):
    req = urllib.request.Request(BASE + path, headers={"User-Agent": ua})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", "replace")
    except Exception as e:
        return 0, str(e)


def check(name, ok, detail=""):
    mark = "ok" if ok else "FAIL"
    print(f"{mark:4} {name} {detail}")
    if not ok:
        failed.append(name)


def expect(path, needle, name=None, code=200, ua=UA):
    status, body = fetch(path, ua=ua)
    name = name or f"{path} ~ {needle}"
    ok = status == code and needle in body
    check(name, ok, f"(status {status})")
    return body


# --- strony ---
pl = expect("/", "<title>", "PL index 200")
en = expect("/en/", "<title>", "EN index 200")
expect("/polityka-prywatnosci.html", "polityka", "PL polityka")
expect("/en/privacy.html", "privacy", "EN privacy")
expect("/404.html", "404", "404 page")
expect("/index.txt", "Lukasz", "index.txt")
expect("/llms.txt", "przybyl.it", "llms.txt")
expect("/robots.txt", "Sitemap:", "robots.txt")
expect("/sitemap.xml", "przybyl.it/en/", "sitemap.xml")
expect("/img/og-image.png", "PNG", "og-image", ua=UA)  # binarny: szukamy naglowka PNG
expect("/img/favicon.svg", "<svg", "favicon.svg")

# --- routing tekstowy (easter egg) ---
status, body = fetch("/", ua="curl/8.0")
check("/ dla curl -> index.txt", status == 200 and "<!doctype" not in body.lower(),
      f"(status {status})")
check("/ dla przegladarki -> HTML", "<!doctype" in pl.lower())

# --- 404 zwraca status 404 z nasza trescia ---
status, body = fetch("/nieistnieje-404-test")
check("ErrorDocument 404", status == 404 and "404" in body, f"(status {status})")

# --- analityka i SEO na stronach ---
for lang, body in (("PL", pl), ("EN", en)):
    for tag, pat in (
        ("Umami script", "umami"),
        ("GTM gated", 'data-consent="analytics"'),
        ("canonical", 'rel="canonical"'),
        ("JSON-LD", 'application/ld+json'),
        ("og:image", 'property="og:image"'),
        ("twitter card", 'name="twitter:card"'),
        ("hreflang", 'hreflang='),
        ("umami events", 'data-umami-event="cta-contact"'),
        ("favicon", 'rel="icon"'),
        ("site.js", "js/site.js"),
        ("privacy link", "privacy" if lang == "EN" else "polityka-prywatnosci"),
    ):
        check(f"{lang}: {tag}", pat in body)

# --- parzystosc kotwic PL <-> EN ---
pl_ids = set(re.findall(r'id="([^"]+)"', pl))
en_ids = set(re.findall(r'id="([^"]+)"', en))
for pair in (("dla-firmy", "for-companies"), ("dla-zespolu", "for-teams")):
    check(f"kotwica {pair[0]}/{pair[1]}",
          pair[0] in pl_ids and pair[1] in en_ids)
# --- linki wewnetrzne trafiaja w istniejace id ---
for lang, body, ids in (("PL", pl, pl_ids), ("EN", en, en_ids)):
    anchors = set(re.findall(r'href="#([^"]+)"', body))
    dead = anchors - ids
    check(f"{lang}: linki #anchor -> id", not dead, f"dead={dead}")

print()
if failed:
    print(f"FAIL: {len(failed)} check(ow)")
    sys.exit(1)
print("All checks passed.")
