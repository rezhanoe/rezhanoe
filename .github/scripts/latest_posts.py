"""Rewrite the README block between POSTS markers from the site's sitemap."""
import re, urllib.request

SITE = "https://rezhanoe.com"
UA = {"User-Agent": "profile-readme-bot"}

def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode()

def posts(sitemap, limit=5):
    found = re.findall(r"<loc>(%s/blog/[^<]+)</loc>\s*(?:<lastmod>([^<]+)</lastmod>)?" % re.escape(SITE), sitemap)
    return sorted(found, key=lambda p: p[1], reverse=True)[:limit]

def title(html):
    m = re.search(r'property="og:title" content="([^"]+)"', html) or re.search(r"<title>([^<·]+)", html)
    return m.group(1).strip()

def render(items):
    return "\n".join(f"- [{t}]({u})" + (f" · {d[:10]}" if d else "") for u, d, t in items)

assert posts("<loc>https://rezhanoe.com/blog/a</loc><lastmod>2026-01-02</lastmod><loc>https://rezhanoe.com/blog</loc>") == [("https://rezhanoe.com/blog/a", "2026-01-02")]

if __name__ == "__main__":
    items = [(u, d, title(get(u))) for u, d in posts(get(f"{SITE}/sitemap.xml"))]
    if not items:
        raise SystemExit("no posts found; README left unchanged")
    readme = open("README.md", encoding="utf-8").read()
    block = f"<!-- POSTS:START -->\n{render(items)}\n<!-- POSTS:END -->"
    new = re.sub(r"<!-- POSTS:START -->.*?<!-- POSTS:END -->", lambda _: block, readme, flags=re.S)
    open("README.md", "w", encoding="utf-8", newline="\n").write(new)
