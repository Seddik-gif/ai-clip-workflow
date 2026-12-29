# Category ranking: which kinds of Shorts gain the most views per day right now.
# Run: python category_ranking.py          (saves a dated copy in ranking/ and compares with the last one)
#      python category_ranking.py --all    (prints every niche, to update CHANNELS)
# Source 1: Veedio, median views per day of the Shorts already doing well in each niche. Not what a new channel should expect.
#           It has no gaming, streamer, podcast or music niche.
# Source 2: Returbe, how many small channels had a Short at 5x their usual views. Covers gaming. Updated about once a month.
import csv, datetime, html, pathlib, re, sys, urllib.request

URL = "https://www.veedio.co/data/best-youtube-shorts-niches"
OUT = pathlib.Path(__file__).resolve().parent / "ranking"
FEW = 15   # fewer videos than this = weak evidence, marked with *
RETURBE = "https://returbe.com/blog/best-youtube-shorts-niches"
# Change this: your channel: (closest Veedio niches, closest Returbe niche). See all niches with --all
CHANNELS = {
    "Example: interviews": (["Motivation", "Mindset"], None),
    "Example: games": ([], "Gaming"),
}

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read().decode("utf-8")

def cells(tr):
    return [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x))).strip() for x in re.findall(r"<t[dh].*?</t[dh]>", tr, re.S)]

def breakouts():
    out = []
    for tr in re.findall(r"<tr.*?</tr>", get(RETURBE), re.S):
        c = cells(tr)
        if len(c) == 5 and c[1].replace(",", "").isdigit() and c[2].endswith("%"):
            out.append((c[0], int(c[1].replace(",", "")), c[2], c[4]))
    return out

def fetch():
    page = get(URL)
    num = lambda s: float(re.sub(r"[^\d.]", "", s) or 0)
    rows = {}
    for tr in re.findall(r"<tr.*?</tr>", page, re.S):
        c = cells(tr)
        if len(c) == 8 and c[0].isdigit():
            rows.setdefault(c[1], dict(rank=int(c[0]), niche=c[1], per_day=int(num(c[2])), views=int(num(c[3])),
                                       age=num(c[4]), length=c[5], videos=int(num(c[6])), fetched=c[7]))
    rows = sorted(rows.values(), key=lambda r: r["rank"])
    if len(rows) < 100 or [r["rank"] for r in rows] != list(range(1, len(rows) + 1)):
        sys.exit(f"The page layout changed: read {len(rows)} niches. Nothing saved. Check {URL}")
    return rows

def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rows = fetch()
    if "--all" in sys.argv:
        print("\n".join(f"{r['rank']} {r['niche']} {r['per_day']:,}" for r in rows))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    today = OUT / f"{datetime.date.today()}.csv"
    old = [f for f in sorted(OUT.glob("*.csv")) if f != today]
    before = {}
    if old:
        with open(old[-1], encoding="utf-8", newline="") as f:
            before = {r["niche"]: int(r["rank"]) for r in csv.DictReader(f)}
    with open(today, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys()); w.writeheader(); w.writerows(rows)

    def line(r):
        was = f"  was {before[r['niche']]}" if r["niche"] in before else ("  new" if before else "")
        return f"{r['rank']:>4}  {r['niche']:<24}{r['per_day']:>11,} a day{r['views']:>13,} views{'  *' if r['videos'] < FEW else ''}{was}"
    print(f"{len(rows)} niches, saved in {today}. Compared with: {old[-1].stem if old else 'nothing yet'}. * = under {FEW} videos, weak evidence")
    print("\nTOP 15"); print("\n".join(map(line, rows[:15])))
    by = {r["niche"]: r for r in rows}
    try:
        br = breakouts()
    except OSError as e:
        br = []; print("\nReturbe could not be read:", e)
    print("\nSMALL CHANNELS BREAKING OUT (Returbe)" if br else "\nNo Returbe table found: check " + RETURBE)
    for n, (name, count, share, million) in enumerate(br, 1):
        print(f"{n:>4}  {name:<24}{count:>5} channels{share:>7} of all   {million} passed 1M")
    print("\nYOUR CHANNELS")
    for ch, (niches, r) in CHANNELS.items():
        print(ch)
        for n in niches:
            print(line(by[n]) if n in by else f"      {n}: no longer in the ranking")
        if not niches:
            print("      no views-per-day number for this subject")
        for n, b in enumerate(br, 1):
            if b[0] == r:
                print(f"      Returbe, {b[0]}: number {n}, {b[1]} channels, {b[3]} passed 1M")

if __name__ == "__main__":
    main()
