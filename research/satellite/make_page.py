"""Build DRAFT_mahadevapura_scorecard.html from metrics.json.   py research/satellite/make_page.py
With --kn, builds the Kannada copy DRAFT_mahadevapura_scorecard_kn.html from page_template_kn.html (same numbers;
lake names as OpenStreetMap gives them, plus OSM's Kannada name from data/osm_named_water.json where it has one)."""
import html, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
KN = "--kn" in sys.argv
m = json.loads((HERE / "metrics.json").read_text(encoding="utf-8"))
lakes = [x for x in m["lakes_osm"]["lakes"] if x.get("water_ha_2019") is not None]
lakes.sort(key=lambda x: -abs(x["water_ha_2026"] - x["water_ha_2019"]))
name_kn = {}
if KN:
    for e in json.loads((HERE / "data" / "osm_named_water.json").read_text(encoding="utf-8")):
        if e.get("tags", {}).get("name:kn"):
            name_kn[f"{e['type']}/{e['id']}"] = e["tags"]["name:kn"]


def f(v):
    return f"{v:,.1f}"


rows = []
for x in lakes[:12]:
    edge = f' <span class="flag">{"ಅಂಚು" if KN else "edge"}</span>' if x.get("boundary_flag") else ""
    kn = next((name_kn[i] for i in x.get("osm_ids", []) if i in name_kn), None)
    kn = f' <span lang="kn" style="color:var(--muted);font-size:.85rem">{html.escape(kn)}</span>' if kn else ""
    d = x["water_ha_2026"] - x["water_ha_2019"]
    cls = "up" if d > 0 else "dn"
    sign = "+" if d > 0 else ""
    rows.append(
        f"<tr><td>{html.escape(x['name'])}{kn}{edge}</td><td>{f(x['water_ha_2019'])}</td><td>{f(x['water_ha_2026'])}</td>"
        f"<td class=\"{cls}\">{sign}{f(d)}</td><td>{f(x['vegetation_ha_2019'])}</td><td>{f(x['vegetation_ha_2026'])}</td></tr>"
    )

sys.path.insert(0, str(HERE))
from sat_chart import green_chart, CHART_CSS, KN_CSS
rob = json.loads((HERE / "mahadevapura_datecheck" / "data" / "robustness_dates.json").read_text(encoding="utf-8"))["dates"]
label = ("2019, 2025 ಮತ್ತು 2026ರ ಜನವರಿಯಿಂದ ಮಾರ್ಚ್‌ವರೆಗಿನ ಪ್ರತಿ ಸ್ಪಷ್ಟ ಉಪಗ್ರಹ ದಿನಾಂಕದಲ್ಲಿ, ಮಹದೇವಪುರದ ಎಷ್ಟು ಪಾಲು ಹಸಿರು ಹೊದಿಕೆ ಇತ್ತು" if KN else
         "Share of Mahadevapura with green cover on every clean satellite date, January to March, in 2019, 2025 and 2026")
chart = green_chart(rob, ["2019-02-13", "2026-02-11"], label, kn=KN)
page = ((HERE / ("page_template_kn.html" if KN else "page_template.html")).read_text(encoding="utf-8").replace("<!--LAKE_ROWS-->", "\n".join(rows))
        .replace("<!--CHART-->", chart).replace("/*CHART_CSS*/", CHART_CSS).replace("/*KN_CSS*/", KN_CSS))
out = HERE / f"DRAFT_mahadevapura_scorecard{'_kn' if KN else ''}.html"
out.write_text(page, encoding="utf-8", newline="\n")
from webp_images import webpify
webpify(out)
print("ok", out.name, len(rows), "lake rows")
