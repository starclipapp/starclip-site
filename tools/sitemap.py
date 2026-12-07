"""sitemap.xml を作り直す。lastmod は、そのページのファイルを最後に直したコミットの日（まだコミットしていない変更があれば今日）。

    python3 tools/sitemap.py

ページを足したら PAGES に足す。英日の組は PAIRS に（hreflang を付ける）。
転送だけのページ（panovi/ panovi2/ panovi20/ panovi_archive_*/ cameraconnect/ app/ jp/app/）と noindex のページは載せない。
"""
import datetime as dt
import subprocess
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://starclip.app"

# (英, 日)
PAIRS = [("/", "/jp/"), ("/support/", "/jp/support/"), ("/privacy/", "/privacy/ja/")]
PAGES = [
    "/jp/answers/soccer-goal-chapters/",
    "/jp/answers/missed-shot/",
    "/anotvremote/", "/anotvremote/support/", "/anotvremote/privacy/",
    "/ouchiremocon/", "/ouchiremocon/support/", "/ouchiremocon/privacy/",
    "/koe/", "/koe/privacy/",
    "/kanagawa-jyteam.html", "/kanagawa-jyteam-map.html",
]


def file_of(path):
    return path.lstrip("/") + "index.html" if path.endswith("/") else path.lstrip("/")


def lastmod(path):
    f = file_of(path)
    assert (ROOT / f).exists(), f
    dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if dirty:
        return dt.datetime.now(ZoneInfo("Asia/Tokyo")).date().isoformat()
    return subprocess.run(["git", "log", "-1", "--format=%cs", "--", f], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.strip()


def main():
    out = ['<?xml version="1.0" encoding="UTF-8"?>',
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for en, ja in PAIRS:
        for u in (en, ja):
            out.append(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{lastmod(u)}</lastmod>")
            out.append(f'    <xhtml:link rel="alternate" hreflang="en" href="{SITE}{en}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="ja" href="{SITE}{ja}"/>')
            out.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{en}"/>\n  </url>')
    for u in PAGES:
        out.append(f"  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{lastmod(u)}</lastmod>\n  </url>")
    out.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("sitemap.xml:", len(PAIRS) * 2 + len(PAGES), "件")


if __name__ == "__main__":
    main()
