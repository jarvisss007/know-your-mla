"""Build DRAFT_bengaluru_lakes.html from lakes.csv, by_constituency.csv and robustness_lakes.csv.

    py research/satellite/bengaluru_lakes/make_lakes_page.py
    py research/satellite/bengaluru_lakes/make_lakes_page.py --kn     Kannada copy, DRAFT_bengaluru_lakes_kn.html
Every number comes from those files. The page describes what the pictures show and nothing about cause.
Then publish with tools/publish_reports.py.
"""
import csv, html, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
E = html.escape
KN = "--kn" in sys.argv
rd = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8-sig")))
lakes, seats, rob = rd("lakes.csv"), rd("by_constituency.csv"), rd("robustness_lakes.csv")
sys.path.insert(0, str(D.parent))
from sat_chart import KN_CSS, KN_NOTE, lang_link


def t(en, kn):
    """English or Kannada wording of a fixed string."""
    return kn if KN else en


# Kannada mode: seat names from the site's official list (data/names_kn.csv); OSM's Kannada lake names from lakes.csv
SEAT_KN = {r["ac_no"]: r["constituency_kn"] for r in csv.DictReader(open(D.parents[2] / "data" / "names_kn.csv", encoding="utf-8-sig"))} if KN else {}
LAKE_KN = {r["name"]: r["name_kn"] for r in lakes if r.get("name_kn")}


def seat_name(no, en):
    if not KN or no not in SEAT_KN:
        return en
    return SEAT_KN[no] + (" (ಪ.ಜಾ.)" if "(SC)" in en else "")


def n0(v): return f"{float(v):,.0f}"
def n1(v): return f"{float(v):,.1f}"
def sgn(v): v = float(v); return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):,.1f}"
def osm(lat, lon): return f'<a href="https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}" target="_blank" rel="noopener">{float(lat):.4f}, {float(lon):.4f}</a>'


def name(r):
    nm = r["name"]
    if nm.startswith("unnamed") or r.get("named_in_osm") == "False":
        nm = t("Unnamed", "ಹೆಸರಿಲ್ಲ") + " (" + nm.replace("unnamed ", "") + ")"
    kn = r.get("name_kn") or ""
    return E(nm) + (f' <span class="kn" lang="kn">{E(kn)}</span>' if kn else "")


def seat(r):
    no = re.match(r"^\d*", r.get("primary_constituency", "")).group(0)
    s = re.sub(r"^\d+\s+", "", r.get("primary_constituency", ""))
    if s.startswith("unnumbered"):
        s = t("edge area, no seat number", "ಅಂಚಿನ ಪ್ರದೇಶ, ಕ್ಷೇತ್ರ ಸಂಖ್ಯೆ ಇಲ್ಲ")
    s = seat_name(no, s)
    return E(s) + (f' <span class="flag">{t("crosses a seat edge", "ಕ್ಷೇತ್ರದ ಗಡಿ ದಾಟುತ್ತದೆ")}</span>' if r.get("crosses_constituency_boundary") == "True" else "")


# ranked lakes: at least 90% of pixels clear on both dates, not inside a larger outline
ranked = [r for r in lakes if float(r["valid_pct_2019"]) >= 90 and float(r["valid_pct_2026"]) >= 90 and not r.get("overlaps_larger_outline")]
checked = {r["name"] for r in rob}
gains = sorted(ranked, key=lambda r: -float(r["water_change_ha"]))[:15]
losses = sorted(ranked, key=lambda r: float(r["water_change_ha"]))[:12]
more = sum(1 for r in ranked if float(r["water_change_ha"]) > 1)
less = sum(1 for r in ranked if float(r["water_change_ha"]) < -1)


def row(r):
    chk = f' <span class="flag">{t("checked on every clear date", "ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ ಪರಿಶೀಲಿಸಲಾಗಿದೆ")}</span>' if r["name"] in checked else ""
    d = float(r["water_change_ha"])
    return (f"<tr><td>{name(r)}{chk}</td><td>{seat(r)}</td><td>{osm(r['lat'], r['lon'])}</td><td>{n1(r['water_ha_2019'])}</td><td>{n1(r['water_ha_2026'])}</td>"
            f"<td class=\"{'up' if d > 0 else 'dn'}\">{sgn(d)}</td><td>{n1(r['green_on_lake_ha_2019'])}</td><td>{n1(r['green_on_lake_ha_2026'])}</td></tr>")


VERDICT = {  # plain-language verdicts for the open-water check, written from robustness_lakes.csv and FINDINGS_DRAFT.md
    "Hesaraghatta Lake": "Holds: more water on every clear 2026 date than on any clear 2019 date.",
    "unnamed way/28069768": "Holds.",
    "Nagadasanahalli Lake": "Holds.",
    "Varthur Lake": "Holds. 2025 was lower than 2019, so the rise came between the 2025 and 2026 seasons.",
    "Kakolu Lake": "Holds.",
    "Bellandur Lake": "Partly seasonal. In January and early February 2026 is lower, but 2019 water fell through March into the 2026 range.",
    "Ramapura Kere": "Holds. 2025 was still close to 2019.",
    "Doddanekundi Lake": "Holds.",
    "unnamed relation/8415449": "Do not quote: water swings between 13 and 115 ha within 2026 alone.",
    "Bagaluru Kere": "Holds.",
    "Muthanalluru Lake": "Holds: less water on every clear 2026 date; green on the lake about doubled.",
    "Kalkere Lake": "Holds, but only 7 clear dates in 2019.",
    "Nagawara Lake": "Recent: about 15 ha on every clear date up to 1 Feb 2026, near zero from 6 Feb 2026. Weeds did not take its place.",
}
VERDICT_KN = {  # the same verdicts in Kannada; "ಸ್ಥಿರ" (holds) is defined under the table
    "Hesaraghatta Lake": "ಸ್ಥಿರ: 2026ರ ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ, 2019ರ ಯಾವುದೇ ಸ್ಪಷ್ಟ ದಿನಾಂಕಕ್ಕಿಂತ ಹೆಚ್ಚು ನೀರು.",
    "unnamed way/28069768": "ಸ್ಥಿರ.",
    "Nagadasanahalli Lake": "ಸ್ಥಿರ.",
    "Varthur Lake": "ಸ್ಥಿರ. 2025ರಲ್ಲಿ ನೀರು 2019ಕ್ಕಿಂತ ಕಡಿಮೆ ಇತ್ತು; ಹೀಗಾಗಿ ಏರಿಕೆ 2025 ಮತ್ತು 2026ರ ಋತುಗಳ ನಡುವೆ ಬಂದದ್ದು.",
    "Kakolu Lake": "ಸ್ಥಿರ.",
    "Bellandur Lake": "ಭಾಗಶಃ ಋತುವಿನದು. ಜನವರಿ ಮತ್ತು ಫೆಬ್ರವರಿ ಆರಂಭದಲ್ಲಿ 2026 ಕಡಿಮೆ ಇದೆ, ಆದರೆ 2019ರ ನೀರು ಮಾರ್ಚ್‌ವರೆಗೆ ಇಳಿಯುತ್ತಾ 2026ರ ವ್ಯಾಪ್ತಿಗೆ ಬಂತು.",
    "Ramapura Kere": "ಸ್ಥಿರ. 2025ರಲ್ಲಿ ಇನ್ನೂ 2019ಕ್ಕೆ ಹತ್ತಿರವಿತ್ತು.",
    "Doddanekundi Lake": "ಸ್ಥಿರ.",
    "unnamed relation/8415449": "ಉಲ್ಲೇಖಿಸಬೇಡಿ: 2026ರೊಳಗೇ ನೀರು 13ರಿಂದ 115 ha ನಡುವೆ ಏರಿಳಿಯುತ್ತದೆ.",
    "Bagaluru Kere": "ಸ್ಥಿರ.",
    "Muthanalluru Lake": "ಸ್ಥಿರ: 2026ರ ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ ಕಡಿಮೆ ನೀರು; ಕೆರೆಯ ಮೇಲಿನ ಹಸಿರು ಸುಮಾರು ಎರಡರಷ್ಟಾಯಿತು.",
    "Kalkere Lake": "ಸ್ಥಿರ, ಆದರೆ 2019ರಲ್ಲಿ ಕೇವಲ 7 ಸ್ಪಷ್ಟ ದಿನಾಂಕಗಳು ಸಿಕ್ಕಿವೆ.",
    "Nagawara Lake": "ಇತ್ತೀಚಿನದು: 1 ಫೆಬ್ರವರಿ 2026ರವರೆಗೆ ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ ಸುಮಾರು 15 ha, 6 ಫೆಬ್ರವರಿ 2026ರಿಂದ ಬಹುತೇಕ ಸೊನ್ನೆ. ಅದರ ಜಾಗದಲ್ಲಿ ಕಳೆ ಬಂದಿಲ್ಲ.",
}
rob_rows = []
for r in rob:
    rng = lambda y: f"{n0(r[f'water_min_{y}'])}–{n0(r[f'water_max_{y}'])} <small>({r[f'n_dates_{y}']} {t('dates', 'ದಿನಾಂಕ')})</small>"
    rkn = f' <span class="kn" lang="kn">{E(LAKE_KN[r["name"]])}</span>' if KN and r["name"] in LAKE_KN else ""
    rob_rows.append(f"<tr><td>{E(r['name'].replace('unnamed ', t('Unnamed ', 'ಹೆಸರಿಲ್ಲ ')))}{rkn}</td><td>{osm(r['lat'], r['lon'])}</td>"
                    f"<td>{n1(r['headline_water_2019'])} → {n1(r['headline_water_2026'])}</td><td>{rng('2019')}</td><td>{rng('2025')}</td><td>{rng('2026')}</td>"
                    f"<td class=\"txt\">{E((VERDICT_KN if KN else VERDICT).get(r['name'], ''))}</td></tr>")

seat_rows = []
for s in sorted(seats, key=lambda s: -float(s["water_ha_2026"])):
    if s["ac_no"] == "0" or int(s["lakes_counted_primary_seat"]) == 0:
        continue
    d = float(s["water_change_ha"])
    seat_rows.append(f"<tr><td>{E(seat_name(s['ac_no'], s['ac_name']))} <small>({t('AC', 'ಕ್ಷೇತ್ರ')} {s['ac_no']})</small></td><td>{s['lakes_counted_primary_seat']}</td><td>{n0(s['water_ha_2019'])}</td>"
                     f"<td>{n0(s['water_ha_2026'])}</td><td class=\"{'up' if d > 0 else 'dn' if d < 0 else ''}\">{sgn(d)}</td>"
                     f"<td>{n0(s['green_on_lake_ha_2019'])}</td><td>{n0(s['green_on_lake_ha_2026'])}</td></tr>")
no_lake = [E(seat_name(s["ac_no"], s["ac_name"])) for s in seats if s["ac_no"] != "0" and int(s["lakes_counted_primary_seat"]) == 0]

# look: the satellite pages' stylesheet
style = re.search(r"<style>.*?</style>", (D.parent / "kanakapura" / "DRAFT_kanakapura_scorecard.html").read_text(encoding="utf-8"), re.S).group(0)
style = style.replace("</style>", "td.txt { text-align: left; min-width: 220px; } td small { color: var(--muted); }\n" + t("", KN_CSS + "\n") + "</style>")

page = f"""<title>Bengaluru's Lakes From Space</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=Noto+Sans+Kannada:wght@400;600&display=swap">
{style}

<div class="wrap">
  <div style="display:grid;gap:8px">
    <span class="eyebrow">Gandaberunda · What changed on the ground</span>
    <h1>Bengaluru's lakes from space, February 2019 and February 2026</h1>
    <span><span class="draft">DRAFT · PILOT · NOT FOR PUBLICATION</span>{lang_link(False)}</span>
  </div>
  <p class="lede">Every lake of 2 hectares or more in Bengaluru Urban district's 28 Assembly constituencies, {len(lakes) - 1} in all, measured in two free Sentinel-2 satellite pictures taken on 13 February 2019 and 11 February 2026. Inside the mapped lake outlines, open water covered 1,486 ha on the first date and 2,608 ha on the second. The lakes that changed most were checked again on every clear picture from January to March of 2019, 2025 and 2026.</p>

  <div class="warn"><strong>Read this first: the pictures show what changed, not why.</strong><p>More open water can mean weeds were cleared, the lake was desilted, or it simply held more rain. Less open water can mean the lake dried, was covered by weeds, or was encroached. Satellite pictures cannot tell these apart, and this page does not try. "Green on lake" is the area inside a lake's outline that looks like living plants, on city lakes mostly floating weeds, which hide water from the test, so read water and green together. Nothing here says who did or allowed anything.</p></div>

  <div class="tiles">
    <div class="tile"><span class="k">Lakes measured</span><span class="v">{len(lakes) - 1}</span><span class="s">2 ha or more; {len(ranked)} clear enough on both dates to rank</span></div>
    <div class="tile"><span class="k">Open water</span><span class="v">+1,122 ha</span><span class="s">1,486 → 2,608 ha inside the lake outlines</span></div>
    <div class="tile"><span class="k">Green on lake</span><span class="v">+255 ha</span><span class="s">2,298 → 2,553 ha, mostly weeds</span></div>
    <div class="tile"><span class="k">Lakes that changed</span><span class="v">{more} up · {less} down</span><span class="s">more than 1 ha more, or less, open water</span></div>
  </div>

  <figure><img src="lakes_change_overview.png" alt="Map of Bengaluru Urban's Assembly constituencies with each lake coloured by its change in open water between February 2019 and February 2026"><figcaption>Each lake coloured by its change in open water, 13 Feb 2019 to 11 Feb 2026. Hesaraghatta alone accounts for 221 ha of the 1,122 ha rise.</figcaption></figure>

  <section class="sec">
    <h2>Is it real? The biggest changes, checked on every clear date</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>Lake</th><th>Location</th><th>Water, Feb 2019 → Feb 2026 (ha)</th><th>Jan–Mar 2019</th><th>Jan–Mar 2025</th><th>Jan–Mar 2026</th><th>What the extra dates show</th></tr></thead>
      <tbody>{''.join(rob_rows)}</tbody>
    </table></div>
    <p class="foot">Open water in hectares on every Sentinel-2 picture from January to March with at least 95% of the lake clear of cloud. "Holds" means every clear 2026 date is on the same side of every clear 2019 date.</p>
  </section>

  <section class="sec">
    <h2>The fifteen biggest rises in open water (hectares)</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>Lake (OpenStreetMap)</th><th>Seat</th><th>Location</th><th>Water 2019</th><th>Water 2026</th><th>Change</th><th>Green on it 2019</th><th>Green on it 2026</th></tr></thead>
      <tbody>{''.join(row(r) for r in gains)}</tbody>
    </table></div>
  </section>

  <section class="sec">
    <h2>The twelve biggest falls in open water (hectares)</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>Lake (OpenStreetMap)</th><th>Seat</th><th>Location</th><th>Water 2019</th><th>Water 2026</th><th>Change</th><th>Green on it 2019</th><th>Green on it 2026</th></tr></thead>
      <tbody>{''.join(row(r) for r in losses)}</tbody>
    </table></div>
    <p class="foot">A fall in water with a similar rise in green usually means weeds spread over the lake. Lakes without the "checked on every clear date" mark were measured on the two dates only, and their change may be seasonal. Been to one of these lakes? <a href="../../../index.html#join">Tell us what you saw</a>.</p>
  </section>

  <section class="sec">
    <h2>By constituency</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>Seat</th><th>Lakes</th><th>Water 2019</th><th>Water 2026</th><th>Change</th><th>Green on lakes 2019</th><th>Green on lakes 2026</th></tr></thead>
      <tbody>{''.join(seat_rows)}</tbody>
    </table></div>
    <p class="foot">Each lake is counted in the seat that holds most of it. No lake of 2 ha or more lies mainly in: {', '.join(no_lake)}. Seat totals include lakes that were partly under cloud on 13 Feb 2019, so their 2019 water may be undercounted.</p>
  </section>

  <section class="sec">
    <h2>Limits</h2>
    <ul class="limits">
      <li>The pictures cannot tell why a lake changed: weed clearance, desilting and rain all add water; drying, weeds and encroachment all remove it.</li>
      <li>One picture a year for the tables. Only the 13 lakes in the first table were checked on other dates; for the rest a change may be seasonal. Green on a lake moves more between dates than water does.</li>
      <li>Lake outlines are today's OpenStreetMap outlines, drawn by volunteers. If a lake is drawn smaller today than it was, any area it lost is invisible here. Lakes not mapped, or under 2 ha, are not counted.</li>
      <li>42 lakes were partly under cloud or shadow on 13 Feb 2019 and are left out of the rankings; they are in the data.</li>
      <li>The thresholds are textbook values (open water: MNDWI above 0; green: NDVI above 0.4), not tuned for Bengaluru's lakes. Shallow, muddy or algae-covered water can fall either side.</li>
      <li>Constituency outlines are DataMeet's digitised 2008 map, with known shifts; lakes near a seat edge may belong to the neighbouring seat. One unnumbered gap in that map holds 22.6% of Bellandur Lake.</li>
      <li>The two dates use different satellites (Sentinel-2A and 2B) and processing versions; the -1000 reflectance offset for products processed from 2022 was applied.</li>
    </ul>
  </section>

  <p class="foot">Data: Copernicus Sentinel-2 L2A via Microsoft Planetary Computer (tile 43PGQ: 13 Feb 2019 Sentinel-2A, 11 Feb 2026 Sentinel-2B, and 57 January–March dates for the check); lake outlines from OpenStreetMap (ODbL); constituency outlines from <a href="https://github.com/datameet/maps" target="_blank" rel="noopener">DataMeet</a> (CC BY 2.5 India). Method, scripts and every number: research/satellite/bengaluru_lakes/ in the repo (FINDINGS_DRAFT.md, lakes.csv). Other seats from space: <a href="../kanakapura/">Kanakapura</a>, <a href="../holenarasipur/">Holenarasipur</a>, <a href="../mahadevapura/">Mahadevapura</a>, <a href="../byatarayanapura/">Byatarayanapura</a>. DRAFT, 7 Dec 2026.</p>
</div>
"""
page_kn = f"""<title>ಉಪಗ್ರಹದಿಂದ ಬೆಂಗಳೂರಿನ ಕೆರೆಗಳು</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=Noto+Sans+Kannada:wght@400;600&display=swap">
{style}

<div class="wrap" lang="kn">
  <div style="display:grid;gap:8px">
    <span class="eyebrow">ಗಂಡಭೇರುಂಡ · ನೆಲದಲ್ಲಿ ಏನು ಬದಲಾಯಿತು</span>
    <h1>ಉಪಗ್ರಹದಿಂದ ಬೆಂಗಳೂರಿನ ಕೆರೆಗಳು, ಫೆಬ್ರವರಿ 2019 ಮತ್ತು ಫೆಬ್ರವರಿ 2026</h1>
    <span><span class="draft">ಕರಡು · ಪ್ರಕಟಣೆಗೆ ಅಲ್ಲ</span>{lang_link(True)}</span>
    {KN_NOTE}
  </div>
  <p class="lede">ಬೆಂಗಳೂರು ನಗರ ಜಿಲ್ಲೆಯ 28 ವಿಧಾನಸಭಾ ಕ್ಷೇತ್ರಗಳಲ್ಲಿರುವ 2 ಹೆಕ್ಟೇರ್ ಅಥವಾ ಅದಕ್ಕಿಂತ ದೊಡ್ಡ ಪ್ರತಿಯೊಂದು ಕೆರೆಯನ್ನು, ಒಟ್ಟು {len(lakes) - 1} ಕೆರೆಗಳನ್ನು, 13 ಫೆಬ್ರವರಿ 2019 ಮತ್ತು 11 ಫೆಬ್ರವರಿ 2026ರಂದು ತೆಗೆದ ಎರಡು ಉಚಿತ Sentinel-2 ಉಪಗ್ರಹ ಚಿತ್ರಗಳಲ್ಲಿ ಅಳೆಯಲಾಗಿದೆ. ನಕ್ಷೆಯಲ್ಲಿರುವ ಕೆರೆಗಳ ಗೆರೆಗಳ ಒಳಗೆ, ತೆರೆದ ನೀರು ಮೊದಲ ದಿನಾಂಕದಲ್ಲಿ 1,486 ha ಮತ್ತು ಎರಡನೆಯ ದಿನಾಂಕದಲ್ಲಿ 2,608 ha ಇತ್ತು. ಹೆಚ್ಚು ಬದಲಾದ ಕೆರೆಗಳನ್ನು 2019, 2025 ಮತ್ತು 2026ರ ಜನವರಿಯಿಂದ ಮಾರ್ಚ್‌ವರೆಗಿನ ಪ್ರತಿ ಸ್ಪಷ್ಟ ಚಿತ್ರದಲ್ಲೂ ಮತ್ತೆ ಪರಿಶೀಲಿಸಲಾಗಿದೆ.</p>

  <div class="warn"><strong>ಮೊದಲು ಇದನ್ನು ಓದಿ: ಚಿತ್ರಗಳು ಏನು ಬದಲಾಯಿತು ಎಂದು ತೋರಿಸುತ್ತವೆ, ಏಕೆ ಬದಲಾಯಿತು ಎಂದು ಅಲ್ಲ.</strong><p>ಹೆಚ್ಚು ತೆರೆದ ನೀರು ಎಂದರೆ ಕಳೆ ತೆಗೆಯಲಾಗಿದೆ, ಕೆರೆಯ ಹೂಳು ತೆಗೆಯಲಾಗಿದೆ, ಅಥವಾ ಕೆರೆಯಲ್ಲಿ ಮಳೆನೀರು ಹೆಚ್ಚು ಉಳಿದಿದೆ ಎಂದು ಆಗಿರಬಹುದು. ಕಡಿಮೆ ತೆರೆದ ನೀರು ಎಂದರೆ ಕೆರೆ ಒಣಗಿದೆ, ಕಳೆ ಮುಚ್ಚಿದೆ, ಅಥವಾ ಒತ್ತುವರಿಯಾಗಿದೆ ಎಂದು ಆಗಿರಬಹುದು. ಉಪಗ್ರಹ ಚಿತ್ರಗಳು ಇವುಗಳನ್ನು ಬೇರ್ಪಡಿಸಿ ಹೇಳಲಾರವು, ಈ ಪುಟವೂ ಅದಕ್ಕೆ ಪ್ರಯತ್ನಿಸುವುದಿಲ್ಲ. "ಕೆರೆಯ ಮೇಲೆ ಹಸಿರು" ಎಂದರೆ ಕೆರೆಯ ಗೆರೆಯೊಳಗೆ ಜೀವಂತ ಸಸ್ಯಗಳಂತೆ ಕಾಣುವ ಪ್ರದೇಶ. ನಗರದ ಕೆರೆಗಳಲ್ಲಿ ಇದು ಹೆಚ್ಚಾಗಿ ತೇಲುವ ಕಳೆ; ಅದು ಕೆಳಗಿನ ನೀರನ್ನು ಪರೀಕ್ಷೆಗೆ ಕಾಣದಂತೆ ಮುಚ್ಚುತ್ತದೆ, ಹೀಗಾಗಿ ನೀರು ಮತ್ತು ಹಸಿರನ್ನು ಒಟ್ಟಿಗೆ ಓದಿ. ಯಾರು ಏನು ಮಾಡಿದರು ಅಥವಾ ಯಾರು ಅದಕ್ಕೆ ಅವಕಾಶ ಕೊಟ್ಟರು ಎಂದು ಈ ಪುಟ ಏನನ್ನೂ ಹೇಳುವುದಿಲ್ಲ.</p></div>

  <div class="tiles">
    <div class="tile"><span class="k">ಅಳೆದ ಕೆರೆಗಳು</span><span class="v">{len(lakes) - 1}</span><span class="s">2 ha ಅಥವಾ ಅದಕ್ಕಿಂತ ದೊಡ್ಡವು; ಅವುಗಳಲ್ಲಿ {len(ranked)} ಕೆರೆಗಳು ಶ್ರೇಣಿ ಮಾಡುವಷ್ಟು ಎರಡೂ ದಿನಾಂಕಗಳಲ್ಲಿ ಸ್ಪಷ್ಟವಾಗಿವೆ</span></div>
    <div class="tile"><span class="k">ತೆರೆದ ನೀರು</span><span class="v">+1,122 ha</span><span class="s">1,486 → 2,608 ha, ಕೆರೆಗಳ ಗೆರೆಗಳ ಒಳಗೆ</span></div>
    <div class="tile"><span class="k">ಕೆರೆಯ ಮೇಲೆ ಹಸಿರು</span><span class="v">+255 ha</span><span class="s">2,298 → 2,553 ha, ಹೆಚ್ಚಾಗಿ ಕಳೆ</span></div>
    <div class="tile"><span class="k">ಬದಲಾದ ಕೆರೆಗಳು</span><span class="v">{more} ಏರಿಕೆ · {less} ಇಳಿಕೆ</span><span class="s">ತೆರೆದ ನೀರು 1 ha ಗಿಂತ ಹೆಚ್ಚು ಏರಿದ ಅಥವಾ ಇಳಿದ ಕೆರೆಗಳು</span></div>
  </div>

  <figure><img src="lakes_change_overview.png" alt="ಬೆಂಗಳೂರು ನಗರದ ವಿಧಾನಸಭಾ ಕ್ಷೇತ್ರಗಳ ನಕ್ಷೆ; ಫೆಬ್ರವರಿ 2019 ಮತ್ತು ಫೆಬ್ರವರಿ 2026ರ ನಡುವೆ ತೆರೆದ ನೀರಿನಲ್ಲಿ ಆದ ಬದಲಾವಣೆಗೆ ತಕ್ಕಂತೆ ಪ್ರತಿ ಕೆರೆಗೆ ಬಣ್ಣ ಹಾಕಲಾಗಿದೆ"><figcaption>13 ಫೆಬ್ರವರಿ 2019ರಿಂದ 11 ಫೆಬ್ರವರಿ 2026ರವರೆಗೆ ತೆರೆದ ನೀರಿನಲ್ಲಿ ಆದ ಬದಲಾವಣೆಗೆ ತಕ್ಕಂತೆ ಪ್ರತಿ ಕೆರೆಗೆ ಬಣ್ಣ. 1,122 ha ಏರಿಕೆಯಲ್ಲಿ 221 ha ಹೆಸರಘಟ್ಟ ಕೆರೆ ಒಂದರದ್ದೇ.</figcaption></figure>

  <section class="sec">
    <h2>ಇದು ನಿಜವೇ? ಅತಿ ದೊಡ್ಡ ಬದಲಾವಣೆಗಳನ್ನು ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ ಪರಿಶೀಲಿಸಲಾಗಿದೆ</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>ಕೆರೆ</th><th>ಸ್ಥಳ</th><th>ನೀರು, ಫೆಬ್ರವರಿ 2019 → ಫೆಬ್ರವರಿ 2026 (ha)</th><th>ಜನವರಿ–ಮಾರ್ಚ್ 2019</th><th>ಜನವರಿ–ಮಾರ್ಚ್ 2025</th><th>ಜನವರಿ–ಮಾರ್ಚ್ 2026</th><th>ಹೆಚ್ಚಿನ ದಿನಾಂಕಗಳು ಏನು ತೋರಿಸುತ್ತವೆ</th></tr></thead>
      <tbody>{''.join(rob_rows)}</tbody>
    </table></div>
    <p class="foot">ಕೆರೆಯ ಕನಿಷ್ಠ 95% ಮೋಡವಿಲ್ಲದೆ ಕಾಣುವ, ಜನವರಿಯಿಂದ ಮಾರ್ಚ್‌ವರೆಗಿನ ಪ್ರತಿ Sentinel-2 ಚಿತ್ರದಲ್ಲಿನ ತೆರೆದ ನೀರು, ಹೆಕ್ಟೇರ್‌ಗಳಲ್ಲಿ. "ಸ್ಥಿರ" ಎಂದರೆ 2026ರ ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕವೂ 2019ರ ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದ ಒಂದೇ ಬದಿಯಲ್ಲಿದೆ: ಎಲ್ಲವೂ ಹೆಚ್ಚು, ಅಥವಾ ಎಲ್ಲವೂ ಕಡಿಮೆ.</p>
  </section>

  <section class="sec">
    <h2>ತೆರೆದ ನೀರಿನಲ್ಲಿ ಅತಿ ದೊಡ್ಡ ಹದಿನೈದು ಏರಿಕೆಗಳು (ಹೆಕ್ಟೇರ್)</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>ಕೆರೆ (OpenStreetMap)</th><th>ಕ್ಷೇತ್ರ</th><th>ಸ್ಥಳ</th><th>ನೀರು 2019</th><th>ನೀರು 2026</th><th>ಬದಲಾವಣೆ</th><th>ಅದರ ಮೇಲೆ ಹಸಿರು 2019</th><th>ಅದರ ಮೇಲೆ ಹಸಿರು 2026</th></tr></thead>
      <tbody>{''.join(row(r) for r in gains)}</tbody>
    </table></div>
  </section>

  <section class="sec">
    <h2>ತೆರೆದ ನೀರಿನಲ್ಲಿ ಅತಿ ದೊಡ್ಡ ಹನ್ನೆರಡು ಇಳಿಕೆಗಳು (ಹೆಕ್ಟೇರ್)</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>ಕೆರೆ (OpenStreetMap)</th><th>ಕ್ಷೇತ್ರ</th><th>ಸ್ಥಳ</th><th>ನೀರು 2019</th><th>ನೀರು 2026</th><th>ಬದಲಾವಣೆ</th><th>ಅದರ ಮೇಲೆ ಹಸಿರು 2019</th><th>ಅದರ ಮೇಲೆ ಹಸಿರು 2026</th></tr></thead>
      <tbody>{''.join(row(r) for r in losses)}</tbody>
    </table></div>
    <p class="foot">ನೀರು ಕಡಿಮೆಯಾಗಿ, ಸುಮಾರು ಅಷ್ಟೇ ಹಸಿರು ಹೆಚ್ಚಾಗಿದ್ದರೆ, ಸಾಮಾನ್ಯವಾಗಿ ಕೆರೆಯ ಮೇಲೆ ಕಳೆ ಹರಡಿದೆ ಎಂದರ್ಥ. "ಪ್ರತಿ ಸ್ಪಷ್ಟ ದಿನಾಂಕದಲ್ಲೂ ಪರಿಶೀಲಿಸಲಾಗಿದೆ" ಗುರುತು ಇಲ್ಲದ ಕೆರೆಗಳನ್ನು ಎರಡೇ ದಿನಾಂಕಗಳಲ್ಲಿ ಅಳೆಯಲಾಗಿದೆ; ಅವುಗಳ ಬದಲಾವಣೆ ಋತುವಿನದು ಆಗಿರಬಹುದು. ಈ ಕೆರೆಗಳಲ್ಲಿ ಯಾವುದಕ್ಕಾದರೂ ನೀವು ಹೋಗಿದ್ದೀರಾ? <a href="../../../index.html#join">ನೀವು ನೋಡಿದ್ದನ್ನು ನಮಗೆ ತಿಳಿಸಿ</a>.</p>
  </section>

  <section class="sec">
    <h2>ಕ್ಷೇತ್ರವಾರು</h2>
    <div class="tablewrap"><table>
      <thead><tr><th>ಕ್ಷೇತ್ರ</th><th>ಕೆರೆಗಳು</th><th>ನೀರು 2019</th><th>ನೀರು 2026</th><th>ಬದಲಾವಣೆ</th><th>ಕೆರೆಗಳ ಮೇಲೆ ಹಸಿರು 2019</th><th>ಕೆರೆಗಳ ಮೇಲೆ ಹಸಿರು 2026</th></tr></thead>
      <tbody>{''.join(seat_rows)}</tbody>
    </table></div>
    <p class="foot">ಪ್ರತಿ ಕೆರೆಯನ್ನು ಅದರ ಹೆಚ್ಚಿನ ಭಾಗ ಇರುವ ಕ್ಷೇತ್ರದಲ್ಲಿ ಎಣಿಸಲಾಗಿದೆ. 2 ha ಅಥವಾ ಅದಕ್ಕಿಂತ ದೊಡ್ಡ ಯಾವ ಕೆರೆಯೂ ಮುಖ್ಯವಾಗಿ ಈ ಕ್ಷೇತ್ರಗಳಲ್ಲಿ ಇಲ್ಲ: {', '.join(no_lake)}. ಕ್ಷೇತ್ರಗಳ ಒಟ್ಟು ಅಂಕಿಗಳಲ್ಲಿ 13 ಫೆಬ್ರವರಿ 2019ರಂದು ಭಾಗಶಃ ಮೋಡದ ಕೆಳಗಿದ್ದ ಕೆರೆಗಳೂ ಸೇರಿವೆ, ಹೀಗಾಗಿ ಅವುಗಳ 2019ರ ನೀರು ಕಡಿಮೆ ಎಣಿಕೆಯಾಗಿರಬಹುದು.</p>
  </section>

  <section class="sec">
    <h2>ಮಿತಿಗಳು</h2>
    <ul class="limits">
      <li>ಕೆರೆ ಏಕೆ ಬದಲಾಯಿತು ಎಂದು ಚಿತ್ರಗಳು ಹೇಳಲಾರವು: ಕಳೆ ತೆಗೆಯುವುದು, ಹೂಳು ತೆಗೆಯುವುದು ಮತ್ತು ಮಳೆ, ಇವೆಲ್ಲವೂ ನೀರನ್ನು ಹೆಚ್ಚಿಸುತ್ತವೆ; ಒಣಗುವುದು, ಕಳೆ ಮತ್ತು ಒತ್ತುವರಿ, ಇವೆಲ್ಲವೂ ನೀರನ್ನು ಕಡಿಮೆ ಮಾಡುತ್ತವೆ.</li>
      <li>ಪಟ್ಟಿಗಳಿಗೆ ವರ್ಷಕ್ಕೆ ಒಂದೇ ಚಿತ್ರ. ಮೊದಲ ಪಟ್ಟಿಯಲ್ಲಿರುವ 13 ಕೆರೆಗಳನ್ನು ಮಾತ್ರ ಬೇರೆ ದಿನಾಂಕಗಳಲ್ಲಿ ಪರಿಶೀಲಿಸಲಾಗಿದೆ; ಉಳಿದವುಗಳ ಬದಲಾವಣೆ ಋತುವಿನದು ಆಗಿರಬಹುದು. ಕೆರೆಯ ಮೇಲಿನ ಹಸಿರು, ನೀರಿಗಿಂತ ಹೆಚ್ಚು ದಿನಾಂಕದಿಂದ ದಿನಾಂಕಕ್ಕೆ ಬದಲಾಗುತ್ತದೆ.</li>
      <li>ಕೆರೆಗಳ ಗೆರೆಗಳು ಸ್ವಯಂಸೇವಕರು ಬರೆದ ಇಂದಿನ OpenStreetMap ಗೆರೆಗಳು. ಒಂದು ಕೆರೆಯನ್ನು ಇಂದು ಹಿಂದಿಗಿಂತ ಚಿಕ್ಕದಾಗಿ ಬರೆದಿದ್ದರೆ, ಅದು ಕಳೆದುಕೊಂಡ ಪ್ರದೇಶ ಇಲ್ಲಿ ಕಾಣುವುದಿಲ್ಲ. ನಕ್ಷೆಯಲ್ಲಿ ಇಲ್ಲದ ಅಥವಾ 2 ha ಗಿಂತ ಸಣ್ಣ ಕೆರೆಗಳನ್ನು ಎಣಿಸಿಲ್ಲ.</li>
      <li>13 ಫೆಬ್ರವರಿ 2019ರಂದು 42 ಕೆರೆಗಳು ಭಾಗಶಃ ಮೋಡ ಅಥವಾ ನೆರಳಿನ ಕೆಳಗಿದ್ದವು; ಅವುಗಳನ್ನು ಶ್ರೇಣಿ ಪಟ್ಟಿಗಳಿಂದ ಹೊರಗಿಡಲಾಗಿದೆ, ಆದರೆ ಅವು ಮಾಹಿತಿ ಕಡತಗಳಲ್ಲಿ ಇವೆ.</li>
      <li>ಮಿತಿ ಮೌಲ್ಯಗಳು ಪಠ್ಯಪುಸ್ತಕದವು (ತೆರೆದ ನೀರು: MNDWI 0ಕ್ಕಿಂತ ಹೆಚ್ಚು; ಹಸಿರು: NDVI 0.4ಕ್ಕಿಂತ ಹೆಚ್ಚು), ಬೆಂಗಳೂರಿನ ಕೆರೆಗಳಿಗೆ ಹೊಂದಿಸಿದವಲ್ಲ. ಆಳವಿಲ್ಲದ, ಕೆಸರಿನ ಅಥವಾ ಪಾಚಿ ಮುಚ್ಚಿದ ನೀರು ಮಿತಿಯ ಯಾವ ಬದಿಗೂ ಬೀಳಬಹುದು.</li>
      <li>ಕ್ಷೇತ್ರಗಳ ಗೆರೆಗಳು DataMeet ಡಿಜಿಟಲ್ ರೂಪಕ್ಕೆ ತಂದ 2008ರ ನಕ್ಷೆಯವು, ಅದರಲ್ಲಿ ಗೊತ್ತಿರುವ ಸ್ಥಳ ತಪ್ಪುಗಳಿವೆ; ಕ್ಷೇತ್ರದ ಅಂಚಿನ ಬಳಿಯ ಕೆರೆಗಳು ಪಕ್ಕದ ಕ್ಷೇತ್ರಕ್ಕೆ ಸೇರಿರಬಹುದು. ಆ ನಕ್ಷೆಯಲ್ಲಿ ಸಂಖ್ಯೆಯಿಲ್ಲದ ಒಂದು ಖಾಲಿ ಜಾಗದಲ್ಲಿ ಬೆಳ್ಳಂದೂರು ಕೆರೆಯ 22.6% ಇದೆ.</li>
      <li>ಎರಡು ದಿನಾಂಕಗಳಿಗೆ ಬೇರೆ ಬೇರೆ ಉಪಗ್ರಹಗಳು (Sentinel-2A ಮತ್ತು 2B) ಮತ್ತು ಬೇರೆ ಸಂಸ್ಕರಣಾ ಆವೃತ್ತಿಗಳು ಬಳಕೆಯಾಗಿವೆ; 2022ರಿಂದ ಸಂಸ್ಕರಿಸಿದ ಚಿತ್ರಗಳಿಗೆ ಬೇಕಾದ -1000 ಪ್ರತಿಫಲನ ತಿದ್ದುಪಡಿಯನ್ನು ಮಾಡಲಾಗಿದೆ.</li>
    </ul>
  </section>

  <p class="foot">ಮಾಹಿತಿ ಮೂಲ: Copernicus Sentinel-2 L2A, Microsoft Planetary Computer ಮೂಲಕ (ಚಿತ್ರ ಹಾಳೆ 43PGQ: 13 ಫೆಬ್ರವರಿ 2019 Sentinel-2A, 11 ಫೆಬ್ರವರಿ 2026 Sentinel-2B, ಮತ್ತು ಪರಿಶೀಲನೆಗಾಗಿ ಜನವರಿ–ಮಾರ್ಚ್‌ನ 57 ದಿನಾಂಕಗಳು); ಕೆರೆಗಳ ಗೆರೆಗಳು OpenStreetMap ನಿಂದ (ODbL); ಕ್ಷೇತ್ರಗಳ ಗೆರೆಗಳು <a href="https://github.com/datameet/maps" target="_blank" rel="noopener">DataMeet</a> ನಿಂದ (CC BY 2.5 India). ವಿಧಾನ, ಸ್ಕ್ರಿಪ್ಟ್‌ಗಳು ಮತ್ತು ಪ್ರತಿಯೊಂದು ಅಂಕಿ: repoದ research/satellite/bengaluru_lakes/ (FINDINGS_DRAFT.md, lakes.csv). ಉಪಗ್ರಹದಿಂದ ಇತರ ಕ್ಷೇತ್ರಗಳು: <a href="../kanakapura/index_kn.html">ಕನಕಪುರ</a>, <a href="../holenarasipur/index_kn.html">ಹೊಳೆನರಸೀಪುರ</a>, <a href="../mahadevapura/index_kn.html">ಮಹದೇವಪುರ</a>, <a href="../byatarayanapura/index_kn.html">ಬ್ಯಾಟರಾಯನಪುರ</a>. ಕರಡು, 7 ಡಿಸೆಂಬರ್ 2026.</p>
</div>
"""

out = D / f"DRAFT_bengaluru_lakes{'_kn' if KN else ''}.html"
out.write_text(page_kn if KN else page, encoding="utf-8", newline="\n")
from webp_images import webpify
webpify(out)
print("ok", out.name, len(ranked), "ranked", more, "up", less, "down")
