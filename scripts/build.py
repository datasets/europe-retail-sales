#!/usr/bin/env python3
"""Retail sales in 36 European countries by month, adjusted for prices, season and working days, from Eurostat
(table sts_trtu_m).

python3 scripts/build.py            fetch, save in archive/, build data/
python3 scripts/build.py --offline  rebuild from archive/
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
Python standard library only.
"""
import csv, datetime, gzip, io, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
API = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/sts_trtu_m/"
# volume of sales, 2021 = 100: all retail trade except cars and motorcycles (G47); online and mail-order firms (G4791)
TABLES = {"retail": ("M.VOL_SLS.G47.SCA.I21.?format=TSV", "sts_trtu_m-retail.tsv.gz", "freq,indic_bt,nace_r2,s_adj,unit,geo", "M,VOL_SLS,G47,SCA,I21"),
          "online": ("M.VOL_SLS.G4791.SCA.I21.?format=TSV", "sts_trtu_m-online.tsv.gz", "freq,indic_bt,nace_r2,s_adj,unit,geo", "M,VOL_SLS,G4791,SCA,I21")}
# Eurostat code: (our code, name)
GEO = {"EU27_2020": ("EU27", "European Union"), "EA21": ("EA21", "Euro area"), "AL": ("AL", "Albania"), "AT": ("AT", "Austria"), "BA": ("BA", "Bosnia and Herzegovina"), "BE": ("BE", "Belgium"), "BG": ("BG", "Bulgaria"), "CH": ("CH", "Switzerland"), "CY": ("CY", "Cyprus"), "CZ": ("CZ", "Czechia"), "DE": ("DE", "Germany"), "DK": ("DK", "Denmark"), "EE": ("EE", "Estonia"), "EL": ("GR", "Greece"),
       "ES": ("ES", "Spain"), "FI": ("FI", "Finland"), "FR": ("FR", "France"), "HR": ("HR", "Croatia"), "HU": ("HU", "Hungary"), "IE": ("IE", "Ireland"), "IT": ("IT", "Italy"), "LT": ("LT", "Lithuania"), "LU": ("LU", "Luxembourg"), "LV": ("LV", "Latvia"), "MD": ("MD", "Moldova"), "ME": ("ME", "Montenegro"), "MK": ("MK", "North Macedonia"), "MT": ("MT", "Malta"), "NL": ("NL", "Netherlands"), "NO": ("NO", "Norway"), "PL": ("PL", "Poland"),
       "PT": ("PT", "Portugal"), "RO": ("RO", "Romania"), "RS": ("RS", "Serbia"), "SE": ("SE", "Sweden"), "SI": ("SI", "Slovenia"), "SK": ("SK", "Slovakia"), "TR": ("TR", "Turkey")}
LEFT_OUT = {"EA19", "EA20", "XK"}   # older make-ups of the euro area; Kosovo has no figures
GAPS = {"IE": [("2005-01", "2021-01")]}   # Ireland has no figures between these months
live = "--offline" not in sys.argv; V = {}
for t, (path, raw, head, fixed) in TABLES.items():
    f = ROOT / "archive" / raw
    if live:
        for i in range(5):
            try: b = urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=180).read(); break
            except OSError:
                if i == 4: raise
                time.sleep(15 * (i + 1))
        b = gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b; assert b.startswith(head.encode()) and b.count(b"\n") > 20, ("not the table", t, b[:200]); f.write_bytes(gzip.compress(b, 9, mtime=0)); time.sleep(2)
    r = csv.reader(io.TextIOWrapper(gzip.open(f), "utf-8"), delimiter="\t"); h = next(r); assert h[0] == head + "\\TIME_PERIOD", h[0]
    for line in r:
        key, geo = line[0].rsplit(",", 1); assert key == fixed and (t, geo) not in V, line[0]; V[t, geo] = {}
        for p, v in zip(h[1:], line[1:]):
            v = v.split()
            if v and v[0] != ":":
                V[t, geo][p.strip()] = float(v[0])
got = {g for t, g in V if t == "retail"}; assert got == set(GEO) | LEFT_OUT, ("countries changed", got ^ (set(GEO) | LEFT_OUT))
num = lambda m: int(m[:4]) * 12 + int(m[5:]); rows = []
for g, (code, name) in sorted(GEO.items(), key=lambda t: (t[1][0] not in ("EU27", "EA21"), t[1][1])):
    s, o = V["retail", g], V.get(("online", g), {}); k = sorted(s)
    assert k and all(num(b) - num(a) == 1 or (a, b) in GAPS.get(code, []) for a, b in zip(k, k[1:])) and all(3 < v < 700 for v in s.values()), ("month missing or not plausible", g)
    assert code == "SE" or abs(sum(s[f"2021-{i:02d}"] for i in range(1, 13)) / 12 - 100) < 1.5, ("base year changed", g)
    if live: assert (datetime.date.today() - datetime.date.fromisoformat(k[-1] + "-01")).days <= (125 if code in ("EU27", "EA21") else 165 if code in ("DE", "FR", "IT", "ES", "PL") else 900), ("source has stopped", g, k[-1])
    for i, m in enumerate(k):
        last = k[i - 11:i + 1] if i > 10 and num(m) - num(k[i - 11]) == 11 else []
        rows.append({"month": m + "-01", "country_code": code, "country": name, "retail_sales": f"{s[m]:.1f}", "retail_sales_12_month_average": f"{sum(s[x] for x in last) / 12:.1f}" if last else "", "online_and_mail_order_sales": f"{o[m]:.1f}" if m in o else ""})
with open(ROOT / "data" / "monthly.csv", "w", newline="") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "rows,", len(GEO), "areas, to", max(x["month"] for x in rows))
