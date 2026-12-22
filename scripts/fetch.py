"""Download the newest Australian Shark-Incident Database and Australia's population into archive/.
    python3 scripts/fetch.py        (standard library only)

Writes archive/incidents-source.csv: the columns used here, for rows with a year. The full CSV is not
kept, because its reference and description columns can name people; its URL, size and sha256 are in
archive/sources.json. Also writes archive/population.csv (31 December each year; ABS historical
population to 1980, ABS quarterly estimates since; the latest quarter for the current year).
"""
import csv, datetime, hashlib, io, json, pathlib, re, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
VERSIONS = "https://zenodo.org/api/records/5612260/versions?sort=version&size=1"
HISTORICAL = "https://www.abs.gov.au/statistics/people/population/historical-population/2021/HPDC1.xlsx"
QUARTERLY = "https://data.api.abs.gov.au/rest/data/ABS,ERP_Q,1.0.0/1.3.TOT.AUS.Q?format=csv&startPeriod=1981"
COLS = ["UIN", "Incident.month", "Incident.year", "Victim.injury", "State", "Location", "Latitude", "Longitude",
        "Site.category", "Shark.common.name", "Shark.scientific.name", "Shark.length.m",
        "Provoked.unprovoked", "Victim.activity"]
files = []


def get(url, name):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(5 * attempt)
    files.append({"name": name, "url": url, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
    return body


def write(name, header, rows):
    with open(ARCHIVE / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


record = json.loads(get(VERSIONS, "Zenodo record (not kept)"))["hits"]["hits"][0]
if record["metadata"]["license"]["id"] != "cc-by-4.0":
    raise SystemExit(f"fetch: licence changed: {record['metadata']['license']}")
csvs = [f for f in record["files"] if f["key"].lower().endswith(".csv")]
if len(csvs) != 1:
    raise SystemExit(f"fetch: expected one CSV in Zenodo record {record['id']}: {[f['key'] for f in record['files']]}")
body = get(csvs[0]["links"]["self"], "incidents-source.csv (extract of this file)")
if csvs[0]["checksum"] != "md5:" + hashlib.md5(body).hexdigest():
    raise SystemExit("fetch: download does not match Zenodo's checksum")
reader = csv.DictReader(io.StringIO(body.decode("utf-8-sig")))
missing = [c for c in COLS if c not in reader.fieldnames]
if missing:
    raise SystemExit(f"fetch: columns missing: {missing}")
incidents = [[r[c] for c in COLS] for r in reader if r["Incident.year"].strip()]

# ABS Table 1: population by sex and state at 31 December, one column per year
book = zipfile.ZipFile(io.BytesIO(get(HISTORICAL, "population.csv (years to 1980)")))
strings = ["".join(re.findall(r"<t[^>]*>([^<]*)", s))
           for s in re.findall(r"(?s)<si>(.*?)</si>", book.read("xl/sharedStrings.xml").decode())]
table = []
for row in re.findall(r"(?s)<row .*?</row>", book.read("xl/worksheets/sheet2.xml").decode()):
    cells = re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)>(?:<f[^>]*>.*?</f>|<f[^>]*/>)?<v>([^<]*)', row)
    table.append({c: strings[int(v)] if 't="s"' in a else v for c, a, v in cells})
head = next(r for r in table if r.get("A") == "Sex")
total = [r for r in table if r.get("A", "").startswith("Person") and r.get("B", "").startswith("Australia")]
if len(total) != 1:
    raise SystemExit("fetch: Australia total not found in ABS Table 1")
old = {int(y): round(float(total[0][c])) for c, y in head.items() if y.isdigit() and c in total[0]}
quarters = {r["TIME_PERIOD"]: int(r["OBS_VALUE"])
            for r in csv.DictReader(io.StringIO(get(QUARTERLY, "population.csv (1981 onwards)").decode("utf-8-sig")))}
if old[1981] != quarters["1981-Q4"]:
    raise SystemExit("fetch: the two ABS population series disagree for 1981")
population = {y: (f"{y}-Q4", n) for y, n in old.items() if y < 1981}
for q in sorted(quarters):
    population[int(q[:4])] = (q, quarters[q])

ARCHIVE.mkdir(exist_ok=True)
write("incidents-source.csv", COLS, incidents)
write("population.csv", ["year", "quarter", "population"], [[y, *population[y]] for y in sorted(population)])
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA,
        "zenodo": {"record": record["id"], "doi": record["doi"], "published": record["metadata"]["publication_date"], "file": csvs[0]["key"]},
        "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
print(f"Zenodo {record['id']} ({record['metadata']['publication_date']}): {len(incidents)} incidents; population to {max(quarters)}")
