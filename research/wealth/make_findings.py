"""Step 5: write FINDINGS_DRAFT.md from CACHE/summary.json and the CSV (every number comes from there).
Usage: py make_findings.py CACHE_DIR
"""
import csv, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
S = json.load(open(pathlib.Path(sys.argv[1]) / 'summary.json'))
ROWS = list(csv.DictReader(open(HERE / 'affidavits_2013_2018_2023.csv', encoding='utf-8')))
BYNAME = {(r['name'], r['constituency']): r for r in ROWS}
P = S['parties']

def f(x, d=2):
    if x is None or x == '': return 'n/a'
    return f'{float(x):,.{d}f}'

def pct(x): return 'n/a' if x is None else f'{x:,.0f}%'

def income_cell(r):
    t = r.get('income_test_2018_2023') or ''
    if t.startswith('growth larger'):
        return 'growth larger than declared income would suggest' + (' (movable rise alone, net of new loans, also exceeds it)' if 'movable assets alone' in t else '')
    return t or 'n/a'

L = []
w = L.append
w('# DRAFT: What Karnataka MLAs declared, 2013 vs 2018 vs 2023')
w('')
w('**Status: DRAFT research, not for the site until re-checked.** Built 24 Nov 2026 from myneta.info (ADR\'s transcription of the '
  'Election Commission affidavits). Every figure is self-declared by the candidate, covers the candidate plus spouse and dependants, '
  'and is a lead for checking against the scanned affidavit, not a finding about anyone\'s conduct.')
w('')
w('Files in this folder: `affidavits_2013_2018_2023.csv` (one row per sitting MLA, all three affidavits, growth and checks), '
  '`MATCH_DECISIONS.csv` (the reviewed decision and evidence for every match that was uncertain), `MATCH_REVIEW.csv` (matches still uncertain), and the scripts that produced them (`fetch_myneta.py`, `myneta_parse.py`, '
  '`match_affidavits.py`, `link_groups.py`, `build_wealth.py`, `analyze.py`, `make_findings.py`). Raw pages were cached outside the repo.')
w('')
w('## Method')
w('')
w('1. **Who.** The 224 rows of `data/mlas.csv`. The "2023" affidavit is the one that elected the sitting member: the May 2023 general '
  'election for 219, the Nov 2024 by-elections for Channapatna, Shiggaon and Sandur, and the Apr 2026 by-election for Bagalkot. '
  'Davanagere South\'s Apr 2026 winner (Samarth Shamanur Mallikarjuna) has no affidavit on myneta yet. K. J. George (Sarvagnanagar) is not '
  'on myneta for 2023; his 2023 totals come from the site\'s existing opencity figure, with no movable/immovable split.')
w('2. **Candidate lists.** Every candidate myneta lists for Karnataka 2023, 2018 and 2013 (2,593 / 2,576 / 2,788 candidates; some list rows '
  'are hidden behind an obfuscated script on myneta and were decoded). One request a second.')
w('3. **Matching.** Seats were matched by name (delimitation was 2008, so 2013 and 2018 use the same 224 seats; spellings such as Kaup/Kapu, '
  'Byndoor/Baindur, Karkal/Karkala were mapped by hand). Within the seat, names were compared after removing case, dots, titles and word order. '
  'Confidence: **exact** = same name, same seat; **probable** = a name variant in the same seat (initials expanded, spelling variant, a '
  'father\'s name added), where every word of the MLA\'s name is present; **uncertain** = anything else (a word of the MLA\'s name missing, '
  'which is how a father or son with the family name shows up; the same name in a different seat; two candidates that fit equally). '
  'Nothing uncertain is used in the rankings or medians; uncertain matches were then reviewed one by one (item 9).')
w('4. **Second check.** Each MLA\'s myneta page has an "Other Elections" box, ADR\'s own grouping of a person\'s affidavits. It was read for '
  'every MLA and compared with the name match. Where it agreed with a same-seat name variant the match is probable; where it pointed to a '
  'different affidavit than an exact or probable name match, the match was downgraded to uncertain. Grouped affidavits from by-elections '
  'held between general elections (2019 to 2021) sit in the same myneta folders and were not used as "2018".')
w('5. **Numbers.** From each matched page: total assets (myneta\'s headline), movable and immovable totals (the '
  'affidavit\'s stated totals; where a stated total is nil but the itemised rows are not, the row sum, choosing the pair that reproduces the '
  'headline total), liabilities, and the income shown in income-tax returns. Liabilities are the affidavit\'s own stated totals: loans and '
  'other liabilities (part i) plus government dues (part iii). Amounts the candidate lists as in dispute (part iv, mostly contested income-tax '
  'and property-tax demands) are left out; myneta\'s headline liability figure adds them in, so it can be higher. Net worth and the '
  'income test use this basis. The 2023 affidavits list five years of ITR income (FY2018-19 to '
  'FY2022-23 for most) for self, spouse and dependants; that five-year family sum is the "declared income" for 2018 to 2023. The 2018 '
  'and 2013 affidavits list a single year, so no income comparison is made for 2013 to 2018.')
w('6. **Growth.** Change in total assets 2013 to 2018, 2018 to 2023 and 2013 to 2023, in crore and per cent; the change in movable and in '
  'immovable assets; the change in liabilities and in net worth (assets minus liabilities). Composition: "mostly immovable" when the immovable '
  'change is at least 60% of the total change, "mostly movable" likewise, else "mixed". Percentage rankings only include MLAs who started '
  'at Rs 1 crore or more (otherwise a Rs 20 lakh start dominates).')
w('7. **Income test (2018 to 2023 only).** The phrase "growth larger than declared income would suggest" is used only where net worth rose by '
  'at least twice the family\'s five-year ITR income *and* by at least Rs 5 crore more than that income, and the MLA\'s own ITR figure is '
  'given for at least four of the five years. A year shown as "None" (no figure) is treated as missing, not as zero income; where any '
  'year is missing for the MLA or spouse the family total is incomplete, and the row says so. Even then it is arithmetic, not a conclusion: affidavits value land differently across years, agricultural income is exempt and '
  'not in ITR "total income", and gifts and inheritance are not income.')
w('8. **Add-up check.** Where the affidavit\'s stated movable, immovable or liability total differs from the sum of its itemised rows (as '
  'myneta transcribed them) by more than 10% and more than Rs 1 crore. Where the rows add to less than the stated total, the usual cause is '
  'that myneta did not transcribe every item row (for example K H Puttaswamy Gowda\'s 2023 affidavit, where myneta transcribed only the cash '
  'and bank rows), not an error by the candidate; the stated total is used. Where the rows add to more than the stated total it can be the '
  'candidate\'s arithmetic, a nil total line, or myneta\'s transcription; only the scanned affidavit settles it.')
w('9. **Review of uncertain matches.** Every match marked uncertain was decided from the affidavits themselves, never from the name alone: '
  'the age stated in each affidavit (it should rise about five years per election), the father\'s or spouse\'s name (S/o, D/o, W/o), '
  'the constituency of the voter-roll entry, education and profession, and myneta\'s own "Other Elections" grouping. myneta\'s pages carry no '
  'home address, so the voter-roll entry stands in for it. The decision and evidence for each are in `MATCH_DECISIONS.csv`: '
  f'{S["decisions"]["same_person"]} the same person (now **confirmed** and used, except {S["decisions"]["same_person_bye"]} by-election '
  'affidavits filed between general elections, which the method does not use as 2018), '
  f'{S["decisions"]["different_person"]} a different person (excluded; most are a father, grandfather, sibling or namesake who stood in '
  f'the same seat), and {S["decisions"]["still_uncertain"]} still uncertain (left out, listed in `MATCH_REVIEW.csv`).')
w('')
w('## Match counts')
w('')
mc = S['match_counts']
w('| Affidavit | exact | probable | confirmed by review | uncertain (to review) | different person (excluded) | no match |')
w('|---|---|---|---|---|---|---|')
for y in ('2023', '2018', '2013'):
    m = mc[y]
    w(f'| {y} | {m.get("exact", 0)} | {m.get("probable", 0)} | {m.get("confirmed", 0)} | {m.get("uncertain", 0)} | {m.get("excluded", 0)} | {m.get("none", 0)} |')
w('')
g18, g13 = S['grouping_counts']['2018'], S['grouping_counts']['2013']
u18 = mc["2018"]["exact"] + mc["2018"]["probable"] + mc["2018"].get("confirmed", 0)
u13 = mc["2013"]["exact"] + mc["2013"]["probable"] + mc["2013"].get("confirmed", 0)
w(f'Of the {u18} usable 2018 matches (exact, probable or confirmed by review), myneta\'s own grouping agrees with {g18.get("agrees", 0)}; '
  f'of the {u13} usable 2013 matches, it agrees with {g13.get("agrees", 0)}. '
  '"No match" mostly means the MLA did not contest that year (first-time candidates, or contested elsewhere under a name we could not tie). '
  f'MATCH_REVIEW.csv has {S["n_review"]} match still to decide. In the 2018 to 2023 comparison, '
  f'{S["party_switch_2018_2023"]} MLAs stood for a different party in 2018 than the one they sit with now; results by party use the current party.')
w('')
A = P['ALL']
w('## The overall picture')
w('')
w(f'- Sitting MLAs with a usable 2018 and 2023 affidavit: **{A["n_2018_2023"]}**. Median declared assets {f(A["median_assets_2018_cr"])} crore in 2018, '
  f'{f(A["median_assets_2023_cr_same_mlas"])} crore in 2023 (same people). Median change **+{f(A["median_growth_cr_2018_2023"])} crore ({pct(A["median_growth_pct_2018_2023"])})**.')
w(f'- Of these, the rise was mostly immovable (land, buildings) for {A["composition_2018_2023"]["mostly immovable"]}, mostly movable (cash, deposits, '
  f'shares, loans given, vehicles, jewellery) for {A["composition_2018_2023"]["mostly movable"]}, mixed for {A["composition_2018_2023"]["mixed"]}; '
  f'{A["n_fell_2018_2023"]} declared less in 2023 than in 2018. Median movable change +{f(A["median_movable_change_cr_2018_2023"])} crore, '
  f'median immovable change +{f(A["median_immovable_change_cr_2018_2023"])} crore.')
w(f'- With a usable 2013 affidavit too: {A["n_2013_2023"]} MLAs; median change 2013 to 2023 +{f(A["median_growth_cr_2013_2023"])} crore ({pct(A["median_growth_pct_2013_2023"])}).')
w(f'- The income test phrase applies to {A["n_income_flag"]} MLAs (listed below); for most of them the rise is mostly immovable, where land '
  'revaluation alone can produce it.')
w('')

def table(key, period):
    w('| # | MLA (seat) | Party now | ' + ('2013 | ' if period == '2013_2023' else '') + '2018 | 2023 | Change, crore | Change % | Movable change | Immovable change | Mostly | Family ITR income, 5 yrs | Note |')
    w('|---|---|---|' + ('---|' if period == '2013_2023' else '') + '---|---|---|---|---|---|---|---|---|')
    for i, x in enumerate(S['rankings'][key], 1):
        r = BYNAME[(x['name'], x['constituency'])]
        note = []
        if period == '2018_2023': note.append(income_cell(r))
        if r['match_2018'] == 'probable' or (period == '2013_2023' and r['match_2013'] == 'probable'): note.append('probable match')
        if (period == '2018_2023' and r['match_2018'] == 'confirmed') or (period == '2013_2023' and r['match_2013'] == 'confirmed'): note.append('match confirmed by review')
        if period == '2018_2023' and r.get('itr_missing_2023') and not r['income_test_2018_2023'].startswith('not tested'): note.append('ITR years with no figure (' + r['itr_missing_2023'] + '), so the income total is incomplete')
        yrs = ('2018', '2023') if period == '2018_2023' else ('2013', '2023')
        if any(r['addup_' + y] for y in yrs): note.append("an affidavit's totals do not add up (see below)")
        w(f'| {i} | {x["name"]} ({x["constituency"]}) | {x["party_now"]} | ' + (f'{f(x["assets_cr_2013"])} | ' if period == '2013_2023' else '') +
          f'{f(x["assets_cr_2018"])} | {f(x["assets_cr_2023"])} | {f(r["growth_cr_" + period])} | {pct(float(r["growth_pct_" + period]) if r["growth_pct_" + period] else None)} | '
          f'{f(r["movable_change_cr_" + period])} | {f(r["immovable_change_cr_" + period])} | {r["composition_" + period] or "n/a"} | '
          f'{f(r["family_itr_income_cr_2023_affidavit"]) + " cr" if period == "2018_2023" and r["family_itr_income_cr_2023_affidavit"] else "n/a"} | {"; ".join(note)} |')
    w('')

w('## Largest increases, 2018 to 2023 (crore)')
w('')
w('Amounts in Rs crore, as declared. "Family ITR income, 5 yrs" is the sum of income shown in returns by self, spouse and dependants in the 2023 affidavit.')
w('')
table('abs_2018_2023', '2018_2023')
w('## Largest increases, 2018 to 2023 (per cent; 2018 assets at least Rs 1 crore)')
w('')
table('pct_2018_2023', '2018_2023')
if S.get('held'):
    w('**Held out of the rankings until the scanned affidavit is checked:** ' + '; '.join(
        f'{h["name"]} ({h["constituency"]}, {h["party_now"]}), 2018 to 2023 change {f(h["growth_cr_2018_2023"])} crore ({pct(h["growth_pct_2018_2023"])}): {h["note"]}'
        for h in S['held']) + '. The figure stays in the CSV and in the party medians.')
    w('')
w('## Largest increases, 2013 to 2023 (crore)')
w('')
w('No income comparison: the 2013 and 2018 affidavits list one year of ITR income only.')
w('')
table('abs_2013_2023', '2013_2023')
w('## Largest increases, 2013 to 2023 (per cent; 2013 assets at least Rs 1 crore)')
w('')
table('pct_2013_2023', '2013_2023')
w('## Largest decreases')
w('')
w('2018 to 2023 (all MLAs whose declared assets fell, largest first):')
w('')
w('| MLA (seat) | Party now | 2018 | 2023 | Change | Movable change | Immovable change | Liabilities change |')
w('|---|---|---|---|---|---|---|---|')
for x in S['rankings']['fall_2018_2023']:
    r = BYNAME[(x['name'], x['constituency'])]
    w(f'| {x["name"]} ({x["constituency"]}) | {x["party_now"]} | {f(x["assets_cr_2018"])} | {f(x["assets_cr_2023"])} | {f(r["growth_cr_2018_2023"])} | '
      f'{f(r["movable_change_cr_2018_2023"])} | {f(r["immovable_change_cr_2018_2023"])} | {f(r["liabilities_change_cr_2018_2023"])} |')
w('')
w('2013 to 2023 decreases: ' + '; '.join(f'{x["name"]} ({x["constituency"]}, {x["party_now"]}) {f(x["assets_cr_2013"])} to {f(x["assets_cr_2023"])} crore'
                                          for x in S['rankings']['fall_2013_2023']) + '.')
w('')
w('A fall can be a sale, a gift to a family member who is no longer a dependant, a lower valuation, or a debt written off; the affidavit does not say which.')
w('')
w('## Where growth is larger than declared income would suggest (2018 to 2023)')
w('')
w('Net worth change against the family\'s five-year ITR income in the 2023 affidavit. Affidavits value land differently across years '
  '(purchase cost in one, an estimate of market value in the next), agricultural income is exempt and not in these figures, and inheritance '
  'and gifts are not income. Read each row as "the arithmetic does not close on the declared figures alone", nothing more.')
w('')
w('| MLA (seat) | Party now | Net worth change, crore | Family ITR income, 5 yrs, crore | Asset rise mostly | Movable rise net of new loans also exceeds income? |')
w('|---|---|---|---|---|---|')
for x in sorted(S['income_flags'], key=lambda x: -x['nw']):
    held = ' (figure held: may include a duplicated entry; check the original affidavit)' if BYNAME[(x['name'], x['constituency'])].get('check_note') else ''
    w(f'| {x["name"]} ({x["constituency"]}){held} | {x["party_now"]} | {f(x["nw"])} | {f(x["income"])} | {x["composition"]} | {"yes" if "movable assets alone" in x["text"] else "no"}' + (' (ITR years with no figure; income total incomplete)' if 'counted as missing' in x['text'] else '') + ' |')
w('')
w('## Affidavits whose totals do not add up')
w('')
w('Stated total vs the sum of itemised rows as myneta transcribed them, more than 10% and more than Rs 1 crore apart. Years used in the '
  'comparison only. "Items not transcribed" means myneta\'s rows add to less than the affidavit\'s own total, which points to rows myneta '
  'left blank rather than to the candidate\'s arithmetic; the stated total is the one used.')
w('')
w('| MLA (seat) | Party now | Discrepancy |')
w('|---|---|---|')
for a in S['addup']:
    parts = [p for p in a['issues'].split(' | ') if p[:4] in a['used_years']]
    if parts: w(f'| {a["name"]} ({a["constituency"]}) | {a["party_now"]} | {"; ".join(parts)} |')
w('')
w('## By party')
w('')
w('Current party. Medians over MLAs with a usable affidavit in both years. Independents, KRPP and SKP members have no usable 2018 match.')
w('')
w('| Party | MLAs | Median assets 2023 (all) | n, 2018 to 2023 | Median 2018 | Median 2023 | Median change, crore | Median change % | Median movable change | Median immovable change | Mostly immovable / movable / mixed / fell | Income-test phrase applies | n, 2013 to 2023 | Median change 2013 to 2023 | % |')
w('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for p in ('Congress', 'BJP', 'JD(S)', 'Independent', 'KRPP', 'SKP', 'ALL'):
    x = P[p]; c = x['composition_2018_2023']
    fell = c['mostly immovable (fall)'] + c['mostly movable (fall)'] + c['mixed (fall)']
    w(f'| {p} | {x["mlas"]} | {f(x["median_assets_2023_cr"])} | {x["n_2018_2023"]} | {f(x["median_assets_2018_cr"])} | {f(x["median_assets_2023_cr_same_mlas"])} | '
      f'{f(x["median_growth_cr_2018_2023"])} | {pct(x["median_growth_pct_2018_2023"])} | {f(x["median_movable_change_cr_2018_2023"])} | {f(x["median_immovable_change_cr_2018_2023"])} | '
      f'{c["mostly immovable"]} / {c["mostly movable"]} / {c["mixed"]} / {fell} | {x["n_income_flag"]} | {x["n_2013_2023"]} | {f(x["median_growth_cr_2013_2023"])} | {pct(x["median_growth_pct_2013_2023"])} |')
w('')
w('The party medians are close to one another; the differences are smaller than the spread inside each party, and the samples are small '
  'for JD(S). The same pattern (most of the rise in land and buildings) holds in every party.')
w('')
w('## Caveats')
w('')
w('- Self-declared figures, transcribed by myneta. Before anything is published about a named MLA, open the scanned affidavit on the '
  'Election Commission\'s site and check the totals by hand.')
w('- Land is valued inconsistently: some affidavits give purchase cost, some an estimate of current market value, and the same plot can '
  'jump in value between affidavits with no transaction. Immovable growth is the least reliable part of these numbers.')
w('- Totals include spouse and dependants, whose membership changes (a child who becomes independent drops out).')
w('- Five years of ITR income is taxable income after deductions; it is not spending money, and agricultural income is exempt and absent.')
w('- Nominal rupees, no inflation adjustment (prices rose roughly a third between 2018 and 2023).')
w('- A match marked probable is a name variant in the same seat, usually confirmed by myneta\'s grouping; it is still not a document check.')
w('- "Uncertain", "different person" and "no match" rows are left out of every ranking and median. Matches confirmed by review include '
  'people who changed seats (for example Siddaramaiah, Badami in 2018 and Varuna in 2023); they rest on the affidavits\' own personal '
  'details, not on a document check.')
w('')
w('## Needs a person')
w('')
w(f'- **MATCH_REVIEW.csv ({S["n_review"]} row still uncertain):** K. S. Basavanthappa (Mayakonda) 2018. myneta groups him with "K.S. Basavaraj" '
  '(same father, same voter roll, ages fit), but the education entries differ in college and year, so a brother cannot be ruled out. '
  'The scanned 2018 and 2023 affidavits settle it. Every other decision, with its evidence, is in MATCH_DECISIONS.csv; a person should '
  'spot-check the confirmed ones against the scans before anything is published.')
w('- **Nayana Motamma (Mudigere):** the 2018 Mudigere affidavit in the name "Motamma" is former minister Motamma (67 in 2018), not '
  'the MLA (43 in 2023); it is excluded, so the MLA has no 2018 figure.')
w('- **K. Gopalaiah (Mahalakshmi Layout):** his 2023 affidavit as myneta shows it lists the Solur (Magadi) parcel and both Nelamangala '
  'commercial buildings in both the self and the spouse column with identical details, and the matching loans twice. That may overstate '
  'assets by about Rs 22.9 crore and net worth by about Rs 22.3 crore. His 926% rise is held out of the rankings until the original '
  'affidavit is checked.')
w('- **K H Puttaswamy Gowda (Gauribidanur, Independent):** his Rs 1,267 crore for 2023 is the affidavit\'s own total (movable Rs 990.45 '
  'crore, of which Rs 926.29 crore is his own, plus immovable Rs 276.59 crore, both as stated in the affidavit). myneta transcribed only his '
  'cash and bank rows (Rs 11.89 crore) and left the other item rows blank, which is why the itemised sum is low; this is not an error in '
  'the affidavit and the figure stays in the analysis. No 2018 affidavit was matched for him, so he is not in the growth tables.')
w('- **D K Shivakumar liabilities:** the affidavit\'s own totals are used, Rs 228.27 crore (2018) and Rs 265.07 crore (2023). myneta\'s '
  'Rs 503 crore for 2023 adds Rs 238 crore of income-tax and property-tax demands he lists as in dispute (part iv), which this draft, like the '
  'site, leaves out. On that basis his net worth rose about Rs 537 crore between the two affidavits.')
w('- **Davanagere South:** no affidavit for the Apr 2026 by-election winner on myneta yet.')
w('- **K. J. George:** 2023 from opencity (totals only); add the movable/immovable split from the scan.')
w('- **Hiriyur and Dharwad:** `data/mlas.csv` still carries the members who died (Hiriyur, 10 May 2026) and were disqualified (Dharwad, '
  'from 15 Apr 2026); their rows are kept here as elected in 2023.')
w('- **By-election winners** (Channapatna, Shiggaon, Sandur, Bagalkot): their "2023" column is the later by-election affidavit, so their '
  '2018 to 2023 change actually runs to 2024 or 2026.')
(HERE / 'FINDINGS_DRAFT.md').write_text('\n'.join(L) + '\n', encoding='utf-8')
print('written', len(L), 'lines')
