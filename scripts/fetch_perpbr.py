"""東証（日本取引所グループ）の「規模別・業種別PER・PBR」の一番新しい月のExcelを取ってきて、data/ に置く。
GitHub Actions から毎月動かす。アプリは data/perpbr-latest.xlsx を読む。"""
import json, os, re, sys, urllib.request
from urllib.parse import urljoin

PAGE = "https://www.jpx.co.jp/markets/statistics-equities/misc/04.html"
UA = {"User-Agent": "Mozilla/5.0 (StockReview monthly update)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()

html = get(PAGE).decode("utf-8", "replace")
cands = []
for href in re.findall(r'href="([^"]+\.xlsx)"', html, re.I):
    m = re.search(r'(20\d{2})(0[1-9]|1[0-2])\D*\.xlsx$', href, re.I)
    if m and "perpbr" in href.lower():
        cands.append((m.group(1) + m.group(2), urljoin(PAGE, href)))
if not cands:
    sys.exit("Excelのリンクが見つかりませんでした（ページの作りが変わったかもしれません）")
ym, url = max(cands)
data = get(url)
os.makedirs("data", exist_ok=True)
if not data.startswith(b"PK"):
    sys.exit("取ってきたファイルがExcelではありませんでした: " + url)
open("data/perpbr-latest.xlsx", "wb").write(data)
json.dump({"ym": ym, "url": url}, open("data/perpbr-latest.json", "w", encoding="utf-8"), ensure_ascii=False)
print("ok", ym, url)
