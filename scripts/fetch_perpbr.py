"""東証（日本取引所グループ）の「規模別・業種別PER・PBR」のExcelを取ってきて、data/ に置く。
GitHub Actions から毎月動かす。
- data/perpbr-latest.xlsx：一番新しい月（アプリの「最新のデータを取得」が読む）
- data/perpbr/YYYYMM.xlsx：月ごとのファイル（買ったときの同業のPERを出すのに使う）。まだ持っていない月だけ取る"""
import json, os, re, sys, time, urllib.request
from urllib.parse import urljoin

PAGE = "https://www.jpx.co.jp/markets/statistics-equities/misc/04.html"
UA = {"User-Agent": "Mozilla/5.0 (StockReview monthly update)"}

def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()

html = get(PAGE).decode("utf-8", "replace")
cands = {}
for href in re.findall(r'href="([^"]+\.xlsx)"', html, re.I):
    m = re.search(r'(20\d{2})(0[1-9]|1[0-2])\D*\.xlsx$', href, re.I)
    if m and "perpbr" in href.lower():
        cands[m.group(1) + m.group(2)] = urljoin(PAGE, href)
if not cands:
    sys.exit("Excelのリンクが見つかりませんでした（ページの作りが変わったかもしれません）")

os.makedirs("data/perpbr", exist_ok=True)
have = []
for ym in sorted(cands):
    path = f"data/perpbr/{ym}.xlsx"
    if not os.path.exists(path):
        data = get(cands[ym])
        if not data.startswith(b"PK"):
            print("Excelではないので飛ばす:", cands[ym]); continue
        open(path, "wb").write(data); time.sleep(1)
    have.append(ym)

ym = max(have)
open("data/perpbr-latest.xlsx", "wb").write(open(f"data/perpbr/{ym}.xlsx", "rb").read())
json.dump({"ym": ym, "url": cands[ym]}, open("data/perpbr-latest.json", "w", encoding="utf-8"), ensure_ascii=False)
json.dump(sorted(have), open("data/perpbr/index.json", "w", encoding="utf-8"))
print("ok", ym, len(have), "months")
