"""Build data/*.csv from archive/ (Australian Shark-Incident Database; ABS population).
    python3 scripts/build.py        (standard library only)

incidents.csv: one row per incident. by-year.csv and by-decade.csv: counts, deaths and rates per head.

Tidying: capitals and stray spaces are evened out, activities and sites are grouped (maps below), a
shark length given as a range becomes its midpoint, and coordinates outside the incident's state are
blanked. The build stops if ids repeat, a year, month, state or outcome is not recognised, too many
values fall outside the maps, too many coordinates are wrong, or the yearly and decade totals don't
match the incidents.
"""
import collections, csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
BOX = {  # south, north, west, east; WA includes the Cocos Islands, NSW Lord Howe Island
    "NSW": (-38, -28, 140, 160), "QLD": (-29.5, -9, 137.5, 156), "WA": (-36, -10, 96, 129.1), "SA": (-39, -26, 128.9, 141.1),
    "VIC": (-39.5, -33.9, 140.9, 150.1), "TAS": (-44.5, -39, 143, 149.5), "NT": (-26.1, -10, 128.9, 138.1)}
ACTIVITY = {
    "swimming": ["swimming", "standing", "standing in water", "wading", "floating", "floating with device excluding board or paddling device"],
    "surfing and boards": ["surfing", "boarding", "body boarding", "bodyboarding", "windsurfing", "kite surfing", "foiling", "windfoiling",
                           "paddleboarding", "stand up paddleboarding", "wakeboarding"],
    "kayak or other small craft": ["unmotorised boating", "surf ski", "kayaking", "ski/kayak/scull", "paddling", "motorised boating"],
    "snorkelling": ["snorkelling"], "spearfishing": ["spearfishing"], "scuba or commercial diving": ["diving", "scuba diving", "scuba"],
    "fishing": ["fishing"], "other": ["other", "hull scraping"], "": ["", "unknown"]}
SITE = {"coast": ["coastal"], "island or offshore reef": ["island open ocean", "island"], "estuary or harbour": ["estuary/harbour"],
        "river": ["river"], "open ocean": ["ocean/pelagic", "open ocean"], "other": ["other", "bay to open ocean", "fish farm"], "": [""]}


def stop(msg):
    raise SystemExit(f"build: {msg}")


def load(name):
    with open(ROOT / "archive" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


unmapped, moved = [], []


def group(table, value):
    for name, values in table.items():
        if value in values:
            return name
    unmapped.append(value)
    return "other"


def tidy_place(s):
    small = {"off", "of", "and", "to", "the", "near", "unknown", "location", "at", "from"}
    words = re.sub(r"(?<![\w'’])[a-z][\w'’]*", lambda m: m[0] if m[0] in small else m[0][0].upper() + m[0][1:], " ".join(s.split()))
    return (words[:1].upper() + words[1:]).strip(" ,")


meta = json.loads((ROOT / "archive" / "sources.json").read_text())
published = meta["zenodo"]["published"]
pub_year, pub_month = int(published[:4]), int(published[5:7])
incidents = []
for raw in load("incidents-source.csv"):
    r = {k: v.strip() for k, v in raw.items()}
    year, month, state = r["Incident.year"], r["Incident.month"].lower(), r["State"].upper()
    injury, provoked = r["Victim.injury"].lower(), r["Provoked.unprovoked"].lower()
    if not re.fullmatch(r"\d{4}", year) or not 1791 <= int(year) <= pub_year or month not in MONTHS:
        stop(f"incident {r['UIN']}: date not recognised: {month} {year}")
    if state not in BOX or injury not in ("fatal", "injured", "uninjured", "unknown") or provoked not in ("provoked", "unprovoked", ""):
        stop(f"incident {r['UIN']}: state, injury or provoked not recognised: {state}, {injury}, {provoked}")
    lat, lon = r["Latitude"], r["Longitude"]
    if lat and lon:
        s, n, w, e = BOX[state]
        if not (s <= float(lat) <= n and w <= float(lon) <= e):
            moved.append((r["UIN"], state, r["Location"], lat, lon))
            lat = lon = ""
    sizes = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", r["Shark.length.m"])]
    if len(sizes) > 2 or any(not 0 < x < 10 for x in sizes):
        stop(f"incident {r['UIN']}: shark length not recognised: {r['Shark.length.m']}")
    shark = r["Shark.common.name"].replace(" Or ", " or ")
    incidents.append({
        "id": int(r["UIN"]), "month": f"{year}-{MONTHS.index(month) + 1:02d}", "year": int(year), "state": state,
        "location": tidy_place(r["Location"]), "latitude": lat, "longitude": lon, "site": group(SITE, r["Site.category"].lower()),
        "shark": "" if shark.lower() == "unknown" else shark,
        "shark_scientific_name": "" if r["Shark.scientific.name"].lower() == "unknown" else r["Shark.scientific.name"],
        "shark_length_m": round(sum(sizes) / len(sizes), 2) if sizes else "",
        "activity": group(ACTIVITY, r["Victim.activity"].lower()), "provoked": provoked,
        "injury": "" if injury == "unknown" else injury})

if len({i["id"] for i in incidents}) != len(incidents):
    stop("incident ids repeat")
if len(unmapped) > 10:
    stop(f"new activity or site values, add them to the maps: {collections.Counter(unmapped)}")
if len(moved) > 5:
    stop(f"coordinates outside the state: {moved}")
incidents.sort(key=lambda i: (i["month"], i["id"]))
write("incidents.csv", incidents)

population = {int(p["year"]): int(p["population"]) for p in load("population.csv")}
last = max(i["year"] for i in incidents)
years = range(1791, last + 1)
if any(y not in population for y in years):
    stop(f"population missing for {[y for y in years if y not in population]}")
# share of the year covered: months before the database was published count, for the publication year
covered = {y: (pub_month - 1) / 12 if y == pub_year else 1 for y in years}


def counts(rows):
    n = collections.Counter(i["injury"] for i in rows)
    un = [i for i in rows if i["provoked"] == "unprovoked"]
    return {"bites": len(rows), "deaths": n["fatal"], "injured": n["injured"], "uninjured": n["uninjured"],
            "unprovoked_bites": len(un), "unprovoked_deaths": sum(i["injury"] == "fatal" for i in un)}


by_year = []
for y in years:
    c = counts([i for i in incidents if i["year"] == y])
    by_year.append({"year": y, **c, "population": population[y], "full_year": "true" if covered[y] == 1 else "false"})
by_decade = []
for d in range(1790, last + 1, 10):
    c = counts([i for i in incidents if i["year"] // 10 * 10 == d])
    span = [y for y in range(d, d + 10) if y in years]
    people = sum(population[y] * covered[y] for y in span) / 1e6
    early = d < 1900  # too few people and records before 1900 for a rate
    by_decade.append({"decade": d, "years": f"{span[0]}-{span[-1]}", **c,
                      "death_share": round(100 * c["deaths"] / c["bites"], 1) if c["bites"] else "",
                      "unprovoked_death_share": round(100 * c["unprovoked_deaths"] / c["unprovoked_bites"], 1) if c["unprovoked_bites"] else "",
                      "bites_per_million_a_year": "" if early else round(c["bites"] / people, 2),
                      "deaths_per_million_a_year": "" if early else round(c["deaths"] / people, 3)})
for table in (by_year, by_decade):
    for k, want in counts(incidents).items():
        if sum(r[k] for r in table) != want:
            stop(f"{k} does not add up to the incidents")
write("by-year.csv", by_year)
write("by-decade.csv", by_decade)
print(f"{len(incidents)} incidents to {incidents[-1]['month']}, {counts(incidents)['deaths']} deaths; "
      f"coordinates blanked: {moved}; put under 'other': {unmapped}")
