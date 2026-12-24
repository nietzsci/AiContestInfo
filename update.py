"""Rebuild README.md and README.zh-CN.md from the open contests on aicontest.info."""
import json
import re
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

SITE = "https://aicontest.info"
SITE_ZH = "https://aicontest.nietzsci.com"
REPO = "https://github.com/nietzsci/AiContestInfo"
BEIJING = timezone(timedelta(hours=8))
NOW = datetime.now(timezone.utc)


def fetch(path):
    req = urllib.request.Request(SITE + path, headers={"User-Agent": "AiContestInfo-list"})
    return json.load(urllib.request.urlopen(req, timeout=60))


def link(text, url):
    return f"[{cell(text)}]({urllib.parse.quote(url, safe=':/?#&=%@+,;~')})"


# Official links get a source tag so organizers can see visits came from this list.
# Signed links (WeChat articles, Feishu docs, forms) break with extra parameters, so they stay as they are.
SKIP_HOSTS = re.compile(r"(^|\.)(mp\.weixin\.qq\.com|feishu\.cn|larksuite\.com|docs\.qq\.com|wj\.qq\.com|forms\.gle|docs\.google\.com|wjx\.cn|wjx\.top|jinshuju\.net|mikecrm\.com)$", re.I)


def tagged(url):
    p = urllib.parse.urlsplit(url)
    if not p.hostname or SKIP_HOSTS.search(p.hostname) or "utm_source=" in p.query.lower() \
            or re.search(r"(^|&)(sign|signature|token|sig|auth|key)=", p.query, re.I):
        return url
    query = p.query + ("&" if p.query and not p.query.endswith("&") else "") + "utm_source=aicontest.info&utm_medium=referral"
    return urllib.parse.urlunsplit((p.scheme, p.netloc, p.path, query, p.fragment))


def when(c):
    return datetime.fromisoformat(c["deadline_utc"].replace("Z", "+00:00"))


def cell(text):
    return " ".join(str(text).split()).replace("|", "\\|")


def still_open(contests):
    return sorted((c for c in contests if c["deadline_utc"] and when(c) > NOW), key=when)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + " --- |" * len(head)]
                     + ["| " + " | ".join(r) + " |" for r in rows])


def english():
    contests = still_open(fetch("/data/contests.json")["contests"])
    total = sum(c["prize_usd"] for c in contests)

    def row(c):
        who = cell(c["restricted_to"]) or "Open"
        if c["chinese_platform"]:
            who += "; Chinese platform account needed"
        host = c["organizer"] or "Official site"
        prize = c["prize"] if c["prize_usd"] else (c["top_prize"] or "Non-cash")
        return [f"{when(c):%b} {when(c).day}, {when(c):%H:%M}",
                f"**[{cell(c['title'])}]({c['page']})**<br>{cell(c['summary'])}",
                cell(prize), link(host, tagged(c["official_site"])), who]

    head = ["Deadline (UTC)", "Contest", "Prize", "Run by", "Who can enter"]
    soon = [c for c in contests if when(c) - NOW <= timedelta(days=7)]
    months = {}
    for c in contests:
        if c not in soon:
            months.setdefault(f"{when(c):%B %Y}", []).append(c)
    body = []
    if soon:
        body.append("## Closing in the next 7 days\n\n" + table(head, map(row, soon)))
    for name, items in months.items():
        label = f"Later in {name}" if soon and name == f"{NOW:%B %Y}" else f"Closing in {name}"
        body.append(f"## {label}\n\n" + table(head, map(row, items)))

    return f"""# AI competitions and hackathons open now

**{len(contests)} contests, ${total:,.0f} in cash prizes.** Updated {NOW:%B} {NOW.day}, {NOW.year}.

Every contest here is open for entry and has been checked against its official rules: the prize, the deadline, who can enter and who runs it. Contests with an entry fee or an organizer we can't identify are left out. "Open" in the last column means no limit to one group; some contests still exclude a few countries, which each contest page lists.

[Website]({SITE}/) · [Deadline calendar]({SITE}/calendar/) · [MCP server]({SITE}/mcp) · Data: [CSV, JSON](data/), [Kaggle](https://www.kaggle.com/datasets/tzscheyuuki/ai-contest-info), [Hugging Face](https://huggingface.co/datasets/nietzsci/ai-contest-info) · [RSS]({SITE}/feed.xml) · [中文](README.zh-CN.md)

{(chr(10) * 2).join(body)}

## Get these in your calendar or your AI

- **Calendar**: subscribe at [{SITE.removeprefix("https://")}/calendar]({SITE}/calendar/) and every deadline shows up in Google Calendar, Apple Calendar or Outlook in your own time zone, with reminders 3 days and 1 day before.
- **Claude, Cursor, ChatGPT and other MCP clients**: add `{SITE}/mcp` as a remote server, no key needed. In Claude Code: `claude mcp add --transport http aicontest {SITE}/mcp`
- **Any other AI**: each contest page has a brief you can copy into the chat to talk through the rules and what to build.
- **Data**: the same list as CSV and JSON in [data/](data/), also on [Kaggle](https://www.kaggle.com/datasets/tzscheyuuki/ai-contest-info) and [Hugging Face](https://huggingface.co/datasets/nietzsci/ai-contest-info), free to reuse under CC BY 4.0.

## Missing or wrong?

[Open an issue]({REPO}/issues/new/choose) with the official link. This list is generated from [AI Contest]({SITE}/) several times a day, so please don't edit the tables in a pull request.

The official site has the final word on rules, prizes and dates. The list is free to reuse under [CC BY 4.0](LICENSE) with a link to [aicontest.info]({SITE}/).
"""


def chinese():
    contests = still_open(fetch("/data/open-zh.json"))
    total = sum(c["prize_usd"] for c in contests)
    can = {"yes": "可以", "no": "不可以", "unknown": "没确认"}

    def row(c):
        at = when(c).astimezone(BEIJING)
        mainland = can.get(c["china_ok"], "没确认") + (f"，{cell(c['audience'])}" if c["audience"] else "")
        return [f"{at.month}月{at.day}日 {at:%H:%M}",
                f"**[{cell(c['title'])}]({c['page']})**<br>{cell(c['summary'])}",
                cell(c["prize"]), link(c["organizer"] or "官网", tagged(c["official_site"])), mainland]

    head = ["截止（北京时间）", "比赛", "奖金", "主办方", "中国大陆能不能参加"]
    soon = [c for c in contests if when(c) - NOW <= timedelta(days=7)]
    months = {}
    for c in contests:
        if c not in soon:
            at = when(c).astimezone(BEIJING)
            months.setdefault((at.year, at.month), []).append(c)
    here = NOW.astimezone(BEIJING)
    body = []
    if soon:
        body.append("## 7 天内截止\n\n" + table(head, map(row, soon)))
    for (y, m), items in months.items():
        label = f"{m} 月晚些时候截止" if soon and (y, m) == (here.year, here.month) else f"{y} 年 {m} 月截止"
        body.append(f"## {label}\n\n" + table(head, map(row, items)))

    return f"""# 正在报名的 AI 比赛和黑客松

**{len(contests)} 场，现金奖金合计约 ${total:,.0f}。** {here.year} 年 {here.month} 月 {here.day} 日更新。

这里的比赛都还在报名，上架前对着官网核过奖金、截止时间、参赛资格和主办方。收报名费的、查不到主办方的不收。

[网站]({SITE_ZH}/) · [截止日历]({SITE_ZH}/calendar/) · [MCP 服务]({SITE_ZH}/mcp) · 数据：[CSV、JSON](data/)、[Kaggle](https://www.kaggle.com/datasets/tzscheyuuki/ai-contest-info)、[Hugging Face](https://huggingface.co/datasets/nietzsci/ai-contest-info) · [English](README.md)

{(chr(10) * 2).join(body)}

## 订阅截止时间，或者让你的 AI 查

- **日历**：到 [截止日历]({SITE_ZH}/calendar/) 订阅，全部截止时间进 Google 日历、Apple 日历或 Outlook，提前 3 天和 1 天提醒。
- **Claude、Cursor 这类支持 MCP 的**：到 [MCP 说明页]({SITE_ZH}/mcp) 接入，接好以后直接问它有什么比赛。
- **其他 AI**：每场比赛的页面上有一段读懂版，复制给 AI，它就知道规则和要做什么。
- **数据**：同一份清单的 CSV 和 JSON 在 [data/](data/)，[Kaggle](https://www.kaggle.com/datasets/tzscheyuuki/ai-contest-info) 和 [Hugging Face](https://huggingface.co/datasets/nietzsci/ai-contest-info) 上也有，按 CC BY 4.0 免费使用。

## 漏了或者写错了

[提一个 issue]({REPO}/issues/new/choose)，带上官网地址。表格每天从 [全球AI大赛]({SITE_ZH}/) 自动生成几次，不用直接改。

规则、奖金和时间以官网为准。清单按 [CC BY 4.0](LICENSE) 开放，转载请带上 [全球AI大赛]({SITE_ZH}/) 的链接。
"""


for name, build in (("README.md", english), ("README.zh-CN.md", chinese)):
    Path(__file__).with_name(name).write_text(build(), encoding="utf-8")
    print("wrote", name)
