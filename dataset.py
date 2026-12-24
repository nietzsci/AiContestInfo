"""Write the contest list as a dataset: data/ai_competitions.csv, data/ai_competitions.jsonl and the dataset card."""
import csv
import json
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

SITE = "https://aicontest.info"
REPO = "https://github.com/nietzsci/AiContestInfo"
NOW = datetime.now(timezone.utc)
OUT = Path("data")

COLUMNS = [
    ("contest_no", "Contest number on AI Contest, like AIC-042"),
    ("title", "Contest name"),
    ("summary", "One sentence on what to build or make"),
    ("organizer", "Who runs it"),
    ("platform", "Hosting platform (Kaggle, Devpost, Zindi and so on), empty when it runs on the organizer's own site"),
    ("format", "Hackathon, Leaderboard or Write-up"),
    ("status", "open, registration_closed (only people already registered can still submit) or ended"),
    ("registration_deadline_utc", "Registration deadline in UTC, empty when there is no separate one"),
    ("submission_deadline_utc", "Submission deadline in UTC"),
    ("prize", "Cash prize pool in the organizer's currency, as the official site states it"),
    ("top_prize", "Largest single prize, cash or physical"),
    ("prize_usd_approx", "Cash prize pool converted to US dollars, approximate, for sorting only"),
    ("who_can_enter", "Eligibility in one or two sentences"),
    ("restricted_to", "Set when only one group can enter, such as students in one country"),
    ("china_only", "true when only people in mainland China can enter"),
    ("chinese_platform", "true when the platform usually needs a Chinese phone number or ID"),
    ("team_max", "Largest team allowed, empty when not stated"),
    ("tags", "Topics, separated by semicolons"),
    ("added_utc", "When the contest was listed on AI Contest"),
    ("page_url", "The contest page on AI Contest, with the full details"),
    ("official_url", "The official site, which has the final word on rules, prizes and dates"),
]


def fetch():
    req = urllib.request.Request(SITE + "/data/contests.json", headers={"User-Agent": "AiContestInfo-dataset"})
    return json.load(urllib.request.urlopen(req, timeout=60))["contests"]


def at(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def status(c):
    due, entry = at(c["deadline_utc"]), at(c["registration_deadline_utc"])
    if due and due <= NOW:
        return "ended"
    if entry and entry <= NOW:
        return "registration_closed"
    return "open"


def row(c):
    return {
        "contest_no": c["no"], "title": c["title"], "summary": c["summary"], "organizer": c["organizer"],
        "platform": c["platform"], "format": c["format"], "status": status(c),
        "registration_deadline_utc": c["registration_deadline_utc"] or "", "submission_deadline_utc": c["deadline_utc"] or "",
        "prize": c["prize"] if c["prize_usd"] else "", "top_prize": c["top_prize"] or "", "prize_usd_approx": c["prize_usd"] or 0,
        "who_can_enter": c["who_can_enter"], "restricted_to": c["restricted_to"], "china_only": str(bool(c["china_only"])).lower(),
        "chinese_platform": str(bool(c["chinese_platform"])).lower(), "team_max": c["team_max"] or "", "tags": "; ".join(c["tags"]),
        "added_utc": c["added_utc"], "page_url": c["page"], "official_url": c["official_site"],
    }


def card(rows):
    open_rows = [r for r in rows if r["status"] == "open"]
    closed = sum(1 for r in rows if r["status"] == "registration_closed")
    ended = sum(1 for r in rows if r["status"] == "ended")
    cash = sum(r["prize_usd_approx"] for r in open_rows)
    cols = "\n".join(f"| `{k}` | {v} |" for k, v in COLUMNS)
    return f"""---
license: cc-by-4.0
language:
- en
pretty_name: Open AI Competitions and Hackathons
size_categories:
- n<1K
task_categories:
- tabular-classification
- text-retrieval
tags:
- ai-competitions
- hackathons
- kaggle
- machine-learning
- deadlines
configs:
- config_name: default
  data_files: ai_competitions.csv
---

# Open AI Competitions and Hackathons

AI competitions and hackathons listed on [AI Contest]({SITE}/), updated {NOW:%B} {NOW.day}, {NOW.year}: {len(open_rows)} open for entry with about ${cash:,.0f} in cash prizes, {closed} whose registration has closed but whose submissions are still open, and {ended} that recently ended.

Each contest is checked against its official site before it is listed: the prize, the deadlines, who can enter and who runs it. Contests with an entry fee, or whose organizer we can't identify, are left out. The official site has the final word on rules, prizes and dates.

## Files

- `ai_competitions.csv`: one row per contest, the columns below
- `ai_competitions.jsonl`: the same rows, plus the prize breakdown, the timeline and the full description of each contest

## Columns

| Column | What it is |
| --- | --- |
{cols}

## Updates and license

The data is rebuilt from {SITE} every day. It is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with a link to [aicontest.info]({SITE}/). The same list is on GitHub at {REPO}, on Kaggle at https://www.kaggle.com/datasets/tzscheyuuki/open-ai-competitions-and-hackathons and on Hugging Face at https://huggingface.co/datasets/nietzsci/ai-competitions, and AI assistants can query it live through the MCP server at {SITE}/mcp.

To report a mistake or get a contest listed, email info@nietzsci.com.
"""


def main():
    contests = fetch()
    contests.sort(key=lambda c: (status(c) == "ended", c["deadline_utc"] or "9"))
    rows = [row(c) for c in contests]
    OUT.mkdir(exist_ok=True)
    with open(OUT / "ai_competitions.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[k for k, _ in COLUMNS])
        w.writeheader()
        w.writerows(rows)
    with open(OUT / "ai_competitions.jsonl", "w", encoding="utf-8") as f:
        for c, r in zip(contests, rows):
            full = dict(r, prizes=c["prizes"], timeline_utc=c["timeline_utc"], details=c["details"])
            f.write(json.dumps(full, ensure_ascii=False) + "\n")
    (OUT / "README.md").write_text(card(rows), encoding="utf-8")
    print(f"wrote {len(rows)} contests to {OUT}/")


def kaggle_meta(dest):
    """Metadata Kaggle reads next to the files: same title, the card without its YAML header."""
    card = (OUT / "README.md").read_text(encoding="utf-8").split("---", 2)[2].strip().split("\n", 1)[1].strip()
    meta = {"title": "Open AI Competitions and Hackathons", "id": "tzscheyuuki/open-ai-competitions-and-hackathons",
            "subtitle": "AI contests open for entry, with prizes, deadlines and eligibility", "description": card,
            "licenses": [{"name": "CC-BY-4.0"}],
            "keywords": ["artificial intelligence", "education", "tabular", "text"],
            "resources": [
                {"path": "ai_competitions.csv", "description": "One row per contest: deadlines, prizes, eligibility and links",
                 "schema": {"fields": [{"name": k, "description": v} for k, v in COLUMNS]}},
                {"path": "ai_competitions.jsonl", "description": "The same rows as JSON lines, plus the prize breakdown, the timeline and the full description of each contest"},
            ]}
    (Path(dest) / "dataset-metadata.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["--kaggle"]:
        kaggle_meta(sys.argv[2])
    else:
        main()
