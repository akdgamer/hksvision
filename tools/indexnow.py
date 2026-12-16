"""Tell IndexNow search engines (Bing, which also feeds ChatGPT search and Copilot, plus Yandex,
Seznam and Naver) that the site's pages have changed.

Run it from the repository root after a deploy has gone live:

    python3 tools/indexnow.py            # every URL in sitemap.xml
    python3 tools/indexnow.py /led-color-analyzer /guides   # only these pages

The key is the <hex>.txt file in the repository root; IndexNow checks it at
https://www.hksvision.com/<key>.txt, so keep that file deployed.
"""
import json
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HOST = "www.hksvision.com"
SITE = f"https://{HOST}"

keys = [p for p in ROOT.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]
if len(keys) != 1:
    sys.exit(f"Expected one IndexNow key file in {ROOT}, found {len(keys)}")
key = keys[0].stem

if len(sys.argv) > 1:
    urls = [a if a.startswith("http") else SITE + "/" + a.lstrip("/") for a in sys.argv[1:]]
else:
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8"))

body = json.dumps({"host": HOST, "key": key, "keyLocation": f"{SITE}/{key}.txt", "urlList": urls}).encode()
req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                             headers={"Content-Type": "application/json; charset=utf-8"})
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print(f"IndexNow: HTTP {r.status} for {len(urls)} URLs")
except urllib.error.HTTPError as e:
    sys.exit(f"IndexNow: HTTP {e.code} {e.reason}: {e.read().decode(errors='replace')[:300]}")
