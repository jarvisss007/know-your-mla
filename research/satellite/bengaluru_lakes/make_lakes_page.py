"""Build DRAFT_bengaluru_lakes.html from lakes.csv, by_constituency.csv and robustness_lakes.csv.

    py research/satellite/bengaluru_lakes/make_lakes_page.py
Every number comes from those files. The page describes what the pictures show and nothing about cause.
Then publish with tools/publish_reports.py.
"""
import csv, html, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
E = html.escape
rd = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8-sig")))
lakes, seats, rob = rd("lakes.csv"), rd("by_constituency.csv"), rd("robustness_lakes.csv")


def n0(v): return f"{float(v):,.0f}"
def n1(v): return f"{float(v):,.1f}"
def sgn(v): v = float(v); return ("+" if v > 0 else "−" if v < 0 else "") + f"{abs(v):,.1f}"
def osm(lat, lon): return f'<a href="https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=16/{lat}/{lon}" target="_blank" rel="noopener">{float(lat):.4f}, {float(lon):.4f}</a>'


def name(r):
    nm = r["name"]
    if nm.startswith("unnamed") or r.get("named_in_osm") == "False":
        nm = "Unnamed (" + nm.replace("unnamed ", "") + ")"
    kn = r.get("name_kn") or ""
    return E(nm) + (f' <span class="kn" lang="kn">{E(kn)}</span>' if kn else "")


def seat(r):
    s = re.sub(r"^\d+\s+", "", r.get("primary_constituency", ""))
    if s.startswith("unnumbered"):
        s = "edge area, no seat number"
    return E(s) + (' <span class="flag">crosses a seat edge</span>' if r.get("crosses_constituency_boundary") == "True" else "")


# ranked lakes: at least 90% of pixels clear on both dates, not inside a larger outline
ranked = [r for r in lakes if float(r["valid_pct_2019"]) >= 90 and float(r["valid_pct_2026"]) >= 90 and not r.get("overlaps_larger_outline")]
checked = {r["name"] for r in rob}
gains = sorted(ranked, key=lambda r: -float(r["water_change_ha"]))[:15]
losses = sorted(ranked, key=lambda r: float(r["water_change_ha"]))[:12]
more = sum(1 for r in ranked if float(r["water_change_ha"]) > 1)
less = sum(1 for r in ranked if float(r["water_change_ha"]) < -1)


def row(r):
    chk = ' <span class="flag">checked on every clear date</span>' if r["name"] in checked else ""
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
rob_rows = []
for r in rob:
    rng = lambda y: f"{n0(r[f'water_min_{y}'])}–{n0(r[f'water_max_{y}'])} <small>({r[f'n_dates_{y}']} dates)</small>"
    rob_rows.append(f"<tr><td>{E(r['name'].replace('unnamed ', 'Unnamed '))}</td><td>{osm(r['lat'], r['lon'])}</td>"
                    f"<td>{n1(r['headline_water_2019'])} → {n1(r['headline_water_2026'])}</td><td>{rng('2019')}</td><td>{rng('2025')}</td><td>{rng('2026')}</td>"
                    f"<td class=\"txt\">{E(VERDICT.get(r['name'], ''))}</td></tr>")

seat_rows = []
for s in sorted(seats, key=lambda s: -float(s["water_ha_2026"])):
    if s["ac_no"] == "0" or int(s["lakes_counted_primary_seat"]) == 0:
        continue
    d = float(s["water_change_ha"])
    seat_rows.append(f"<tr><td>{E(s['ac_name'])} <small>(AC {s['ac_no']})</small></td><td>{s['lakes_counted_primary_seat']}</td><td>{n0(s['water_ha_2019'])}</td>"
                     f"<td>{n0(s['water_ha_2026'])}</td><td class=\"{'up' if d > 0 else 'dn' if d < 0 else ''}\">{sgn(d)}</td>"
                     f"<td>{n0(s['green_on_lake_ha_2019'])}</td><td>{n0(s['green_on_lake_ha_2026'])}</td></tr>")
no_lake = [E(s["ac_name"]) for s in seats if s["ac_no"] != "0" and int(s["lakes_counted_primary_seat"]) == 0]

# look: the satellite pages' stylesheet
style = re.search(r"<style>.*?</style>", (D.parent / "kanakapura" / "DRAFT_kanakapura_scorecard.html").read_text(encoding="utf-8"), re.S).group(0)
style = style.replace("</style>", "td.txt { text-align: left; min-width: 220px; } td small { color: var(--muted); }\n</style>")

page = f"""<title>Bengaluru's Lakes From Space</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@500;700&family=Inter:wght@400;600&family=Noto+Sans+Kannada:wght@400;600&display=swap">
{style}

<div class="wrap">
  <div style="display:grid;gap:8px">
    <span class="eyebrow">Gandaberunda · What changed on the ground</span>
    <h1>Bengaluru's lakes from space, February 2019 and February 2026</h1>
    <span><span class="draft">DRAFT · PILOT · NOT FOR PUBLICATION</span></span>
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
out = D / "DRAFT_bengaluru_lakes.html"
out.write_text(page, encoding="utf-8", newline="\n")
sys.path.insert(0, str(D.parent))
from webp_images import webpify
webpify(out)
print("ok", out.name, len(ranked), "ranked", more, "up", less, "down")
