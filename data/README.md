---
license: cc-by-4.0
language:
- en
pretty_name: "AI Contest: Open AI Competitions and Hackathons"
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

# AI Contest: Open AI Competitions and Hackathons

AI competitions and hackathons listed on [AI Contest](https://aicontest.info/), updated December 24, 2026: 268 open for entry with about $31,530,247 in cash prizes, 11 whose registration has closed but whose submissions are still open, and 65 that recently ended.

Each contest is checked against its official site before it is listed: the prize, the deadlines, who can enter and who runs it. Contests with an entry fee, or whose organizer we can't identify, are left out. The official site has the final word on rules, prizes and dates.

## Files

- `ai_competitions.csv`: one row per contest, the columns below
- `ai_competitions.jsonl`: the same rows, plus the prize breakdown, the timeline and the full description of each contest

## Columns

| Column | What it is |
| --- | --- |
| `contest_no` | Contest number on AI Contest, like AIC-042 |
| `title` | Contest name |
| `summary` | One sentence on what to build or make |
| `organizer` | Who runs it |
| `platform` | Hosting platform (Kaggle, Devpost, Zindi and so on), empty when it runs on the organizer's own site |
| `format` | Hackathon, Leaderboard or Write-up |
| `status` | open, registration_closed (only people already registered can still submit) or ended |
| `registration_deadline_utc` | Registration deadline in UTC, empty when there is no separate one |
| `submission_deadline_utc` | Submission deadline in UTC |
| `prize` | Cash prize pool in the organizer's currency, as the official site states it |
| `top_prize` | Largest single prize, cash or physical |
| `prize_usd_approx` | Cash prize pool converted to US dollars, approximate, for sorting only |
| `who_can_enter` | Eligibility in one or two sentences |
| `restricted_to` | Set when only one group can enter, such as students in one country |
| `china_only` | true when only people in mainland China can enter |
| `chinese_platform` | true when the platform usually needs a Chinese phone number or ID |
| `team_max` | Largest team allowed, empty when not stated |
| `tags` | Topics, separated by semicolons |
| `added_utc` | When the contest was listed on AI Contest |
| `page_url` | The contest page on AI Contest, with the full details |
| `official_url` | The official site, which has the final word on rules, prizes and dates |

## Updates and license

The data is rebuilt from https://aicontest.info every day. It is free to use under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) with a link to [aicontest.info](https://aicontest.info/). The same list is on GitHub at https://github.com/nietzsci/AiContestInfo, on Kaggle at https://www.kaggle.com/datasets/tzscheyuuki/ai-contest-info and on Hugging Face at https://huggingface.co/datasets/nietzsci/ai-contest-info, and AI assistants can query it live through the MCP server at https://aicontest.info/mcp.

To report a mistake or get a contest listed, email info@nietzsci.com.
