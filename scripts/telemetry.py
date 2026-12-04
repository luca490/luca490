#!/usr/bin/env python3
# Profile README Studio · (c) 2026 Emilly Budri · MIT · https://github.com/emillybudri/profile-readme-studio
"""The activity panel: three stat cards, the contribution calendar and the
language mix, drawn from the GitHub API with the standard library only.

Tokens (set as repository secrets, passed in by the workflow):
  PROFILE_TOKEN   personal token of the profile owner (recommended)
                  classic: scopes  read:user  (+ repo for profile views)
                  fine-grained: this repo → Administration: read (views),
                  all repos → Metadata: read; the calendar needs no scope
  GITHUB_TOKEN    the workflow token, used as a fallback (public data only)

What each stat needs
  commits     calendar total; private work counts only with PROFILE_TOKEN and
              "Private contributions" switched on in your profile settings
  views       /repos/{you}/{you}/traffic/views: only a personal token can
              read it; history is kept in data/views.json because the API
              only returns the last 14 days
  followers, stars, repos   public data, any token or none
"""

import io
import json
import os
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

import theme
from svgkit import esc, frame, paper, radius, svg_open, text_width, texture

ROOT = theme.ROOT
USER = os.environ.get("GH_USER") or ""
PERSONAL = os.environ.get("PROFILE_TOKEN", "")
TOKEN = PERSONAL or os.environ.get("GITHUB_TOKEN", "")
VIEWS_FILE = os.path.join(ROOT, "data", "views.json")
DEMO = os.environ.get("PROFILE_DEMO") == "1"   # build.py --demo: sample data, no network
LANG_COLORS = ("accent", "secondary", "tertiary", "accent_soft", "ink3", "line")


def api(url, data=None, token=None):
    headers = {"User-Agent": "profile-readme-studio", "Accept": "application/vnd.github+json"}
    tok = TOKEN if token is None else token
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(url, data=body, headers=headers)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.load(r)


def fmt(v):
    if v is None:
        return "–"
    if v >= 1000:
        return f"{v / 1000:.1f}k".replace(".0k", "k")
    return f"{v:,}"


# ── data ─────────────────────────────────────────────────────────────────

def repos():
    base = ("https://api.github.com/user/repos?affiliation=owner&visibility=all" if PERSONAL
            else f"https://api.github.com/users/{USER}/repos?type=owner")
    out = []
    for page in range(1, 6):
        batch = api(f"{base}&per_page=100&page={page}")
        out += batch
        if len(batch) < 100:
            break
    return [r for r in out if not r.get("fork")]


def languages(all_repos, ignore):
    # "language" on a repo is only the dominant one; summing bytes per repo is
    # the honest mix of what was actually written.
    mix = {}
    for r in all_repos:
        try:
            for lang, size in api(r["languages_url"]).items():
                if lang not in ignore:
                    mix[lang] = mix.get(lang, 0) + size
        except Exception as e:
            print("languages unavailable for", r.get("name"), e)
    return mix


def views():
    """Accumulate daily views by date: idempotent, windows may overlap."""
    record = {"inherited": 0, "days": {}}
    try:
        with io.open(VIEWS_FILE, encoding="utf-8") as f:
            record.update(json.load(f))
    except FileNotFoundError:
        pass
    uniques = None
    repo = os.environ.get("GITHUB_REPOSITORY") or f"{USER}/{USER}"
    if PERSONAL:
        try:
            t = api(f"https://api.github.com/repos/{repo}/traffic/views", token=PERSONAL)
            uniques = t.get("uniques")
            for d in t.get("views", []):
                record["days"][d["timestamp"][:10]] = d["count"]
            os.makedirs(os.path.dirname(VIEWS_FILE), exist_ok=True)
            with io.open(VIEWS_FILE, "w", encoding="utf-8") as f:
                json.dump(record, f, indent=2, sort_keys=True)
        except urllib.error.HTTPError as e:
            hint = {401: "token invalid or expired", 403: "token lacks traffic permission",
                    404: f"token cannot see {repo}"}.get(e.code, "unexpected error")
            print(f"views: HTTP {e.code} — {hint}")
    total = record["inherited"] + sum(record["days"].values())
    return (total or None), uniques


GQL = """query($login:String!){user(login:$login){contributionsCollection{
  restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""


def calendar():
    if TOKEN:
        try:
            r = api("https://api.github.com/graphql", {"query": GQL, "variables": {"login": USER}})
            c = r["data"]["user"]["contributionsCollection"]
            cal = c["contributionCalendar"]
            cal["private"] = c.get("restrictedContributionsCount") or 0
            return cal
        except Exception as e:
            print("graphql unavailable, falling back to public events:", e)
    # no token: approximate from public events (last ~90 days only)
    count = {}
    try:
        for page in (1, 2, 3):
            for ev in api(f"https://api.github.com/users/{USER}/events/public?per_page=100&page={page}"):
                day = (ev.get("created_at") or "")[:10]
                n = len(ev.get("payload", {}).get("commits", [])) if ev.get("type") == "PushEvent" else 1
                count[day] = count.get(day, 0) + max(n, 1)
    except Exception as e:
        print("events unavailable:", e)
    today = datetime.now(timezone.utc).date()
    end = today + timedelta(days=(5 - today.weekday()) % 7)        # finish on Saturday
    start = end - timedelta(days=52 * 7 - 1)
    weeks, cur, d = [], [], start
    while d <= end:
        cur.append({"date": d.isoformat(), "weekday": (d.weekday() + 1) % 7,
                    "contributionCount": count.get(d.isoformat(), 0)})
        if len(cur) == 7:
            weeks.append({"contributionDays": cur})
            cur = []
        d += timedelta(days=1)
    return {"totalContributions": sum(count.values()), "weeks": weeks, "private": 0}


def streaks(days):
    current = 0
    for i, d in enumerate(reversed(days)):
        if d["contributionCount"] > 0:
            current += 1
        elif i == 0:
            continue                      # today is not over yet
        else:
            break
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] > 0 else 0
        best = max(best, run)
    return current, best


def demo_data():
    """Deterministic sample data, for previews before any token exists."""
    import random
    rnd = random.Random(7)
    today = datetime.now(timezone.utc).date()
    end = today + timedelta(days=(5 - today.weekday()) % 7)
    start = end - timedelta(days=52 * 7 - 1)
    weeks, cur, d = [], [], start
    while d <= end:
        busy = d.weekday() < 5 and rnd.random() < 0.72 and d <= today
        cur.append({"date": d.isoformat(), "weekday": (d.weekday() + 1) % 7,
                    "contributionCount": rnd.randint(1, 14) if busy else 0})
        if len(cur) == 7:
            weeks.append({"contributionDays": cur})
            cur = []
        d += timedelta(days=1)
    total = sum(x["contributionCount"] for w in weeks for x in w["contributionDays"])
    profile = {"followers": 1284, "public_repos": 48}
    mix = {"TypeScript": 540, "CSS": 180, "JavaScript": 140, "Python": 90, "MDX": 30}
    sample_repos = [{"stargazers_count": n} for n in (812, 240, 96, 31, 7)]
    return profile, sample_repos, {"totalContributions": total, "weeks": weeks, "private": 0}, (18400, 312), mix


# ── drawing ──────────────────────────────────────────────────────────────

def stat(x, label, value, foot, color, delay, font):
    return f"""
    <g class="rise" style="animation-delay:{delay}s">
      <rect x="{x}" y="22" width="294" height="96" rx="{radius(20)}" fill="{{{{c:surface}}}}" stroke="{{{{c:{color}}}}}" stroke-opacity=".35" stroke-width="1.5"/>
      <circle cx="{x + 26}" cy="50" r="4.5" fill="{{{{c:{color}}}}}"/>
      <text x="{x + 40}" y="54" font-size="10" font-weight="600" letter-spacing="2.2" fill="{{{{c:{color}}}}}">{esc(label)}</text>
      <text x="{x + 24}" y="98" font-size="34" font-weight="700" letter-spacing="-.5" fill="{{{{c:ink}}}}" font-family="{font}">{esc(value)}</text>
      <text x="{x + 270}" y="98" text-anchor="end" font-size="9.5" letter-spacing="1.2" fill="{{{{c:ink3}}}}" font-family="{{{{t:_font.mono}}}}">{esc(foot)}</text>
    </g>"""


def grid(cal, months, weekdays):
    cell, gap, x0, y0 = 13, 4, 76, 178
    step = cell + gap
    weeks = cal["weeks"][-52:]
    days = [d for w in weeks for d in w["contributionDays"]]
    peak = max((d["contributionCount"] for d in days), default=0) or 1
    rects, marks, last = [], [], None
    for wi, w in enumerate(weeks):
        for d in w["contributionDays"]:
            c = d["contributionCount"]
            level = 0 if c == 0 else min(4, 1 + int(3 * c / peak))
            rects.append(f'<rect x="{x0 + wi * step}" y="{y0 + d["weekday"] * step}" width="{cell}" height="{cell}" '
                         f'rx="3.5" fill="{{{{c:heat{level}}}}}"/>')
        first = w["contributionDays"][0]["date"]
        m = int(first[5:7])
        if m != last and int(first[8:10]) <= 7:
            marks.append(f'<text x="{x0 + wi * step}" y="168" font-size="9.5" fill="{{{{c:ink3}}}}">{esc(months[m - 1])}</text>')
            last = m
    labels = "".join(f'<text x="66" y="{y0 + i * step + 10}" font-size="9" text-anchor="end" fill="{{{{c:ink3}}}}">{esc(weekdays[k])}</text>'
                     for k, i in enumerate((1, 3, 5)))
    legend = "".join(f'<rect x="{850 + i * 17}" y="303" width="12" height="12" rx="3" fill="{{{{c:heat{i}}}}}"/>' for i in range(5))
    # one reveal wave for the whole grid keeps the file small
    body = f'<g class="reveal">{"".join(rects)}</g>'
    return body, "".join(marks), labels, legend, streaks(days)


def bar(mix):
    items = sorted(mix.items(), key=lambda kv: -kv[1])
    total_all = sum(v for _, v in items) or 1
    items = [(k, v) for k, v in items if v / total_all >= 0.02][:6]
    total = sum(v for _, v in items)
    if not total:
        return '<rect x="76" y="358" width="880" height="14" rx="7" fill="{{c:inset}}"/>', ""
    segs, legend, x = [], [], 76
    for i, (name, size) in enumerate(items):
        w = max(12, round(880 * size / total)) - 3
        segs.append(f'<rect x="{x}" y="358" width="{w}" height="14" rx="7" fill="{{{{c:{LANG_COLORS[i]}}}}}"/>')
        lx = 76 + i * 148
        pct = f" {100 * size / total:.0f}%"
        legend.append(f'<circle cx="{lx + 5}" cy="398" r="5" fill="{{{{c:{LANG_COLORS[i]}}}}}"/>'
                      f'<text x="{lx + 17}" y="402" font-size="11.5" fill="{{{{c:ink}}}}">{esc(name)}'
                      f'<tspan fill="{{{{c:ink3}}}}">{pct}</tspan></text>')
        x += w + 3
    return f'<g class="grow" style="transform-origin:76px 0">{"".join(segs)}</g>', "".join(legend)


def build(brand):
    cfg = brand.get("telemetry", {})
    L = cfg.get("labels", {})
    months = cfg.get("months") or "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    weekdays = cfg.get("weekdays") or ["Mon", "Wed", "Fri"]
    offset = cfg.get("utc_offset_hours", 0)
    wanted = cfg.get("stats", ["views", "commits", "followers"])[:3]
    if "views" in wanted and not PERSONAL and not DEMO:
        # profile views need a personal token; show stars until one exists
        print("views need PROFILE_TOKEN (see references/github-setup.md); showing stars instead")
        wanted = ["stars" if k == "views" else k for k in wanted]

    if DEMO:
        profile, all_repos, cal, (total_views, uniques), lang_mix = demo_data()
    else:
        profile = {}
        try:
            profile = api(f"https://api.github.com/users/{USER}")
        except Exception as e:
            print("profile unavailable:", e)
        all_repos = []
        try:
            all_repos = repos()
        except Exception as e:
            print("repositories unavailable:", e)
        cal = calendar()
        total_views, uniques = views() if "views" in wanted else (None, None)
        lang_mix = languages(all_repos, set(cfg.get("ignore_languages", [])))
    private = cal.get("private", 0)

    values = {
        "views": (L.get("views", "PROFILE VIEWS"), fmt(total_views),
                  (L.get("views_foot", "{n} PEOPLE / 14 DAYS").format(n=fmt(uniques)) if uniques is not None
                   else L.get("views_since", "ALL TIME"))),
        "commits": (L.get("commits", "CONTRIBUTIONS"), fmt(cal["totalContributions"] + private),
                    L.get("commits_foot_private", "PUBLIC + PRIVATE") if (private or PERSONAL)
                    else L.get("commits_foot", "LAST 12 MONTHS")),
        "followers": (L.get("followers", "FOLLOWERS"), fmt(profile.get("followers")), L.get("followers_foot", "ON GITHUB")),
        "stars": (L.get("stars", "STARS EARNED"), fmt(sum(r.get("stargazers_count", 0) for r in all_repos)),
                  L.get("stars_foot", "ACROSS REPOS")),
        "repos": (L.get("repos", "REPOSITORIES"), fmt(len(all_repos) or profile.get("public_repos")),
                  L.get("repos_foot", "OWNED")),
    }
    colors = ("accent", "tertiary", "secondary")
    font = "{{t:_font.display}}"
    cards = "".join(stat(40 + i * 313, *values[k], colors[i], i * .1, font) for i, k in enumerate(wanted))

    cells, marks, labels, legend, (cur, best) = grid(cal, months, weekdays)
    langbar, langlegend = bar(lang_mix)
    stamp = datetime.now(timezone(timedelta(hours=offset))).strftime(cfg.get("stamp_format", "%Y.%m.%d · %H:%M"))
    streak_txt = L.get("streak", "streak {cur}d · best {best}d").format(cur=fmt(cur), best=fmt(best))

    css = """
      .reveal{animation:reveal 1.4s ease-out .2s both}
      @keyframes reveal{from{opacity:0;clip-path:inset(0 100% 0 0)}to{opacity:1;clip-path:inset(0 0 0 0)}}
"""
    H = 448
    label = (f"GitHub activity of {USER}: " + ", ".join(f"{v[0].title()} {v[1]}" for v in (values[k] for k in wanted))
             + f". {streak_txt}.")
    return f"""{svg_open(1000, H, label, css, paper(1000, H))}
  <g clip-path="url(#paper-clip)">
    <rect width="1000" height="{H}" fill="url(#paper)"/>{texture(1000, H)}
    <g font-family="{{{{t:_font.body}}}}">
      {cards}
      <text x="76" y="150" font-size="10" font-weight="600" letter-spacing="2.2" fill="{{{{c:accent}}}}">{esc(L.get("calendar", "CONTRIBUTION CALENDAR"))}</text>
      <text x="956" y="150" text-anchor="end" font-size="10" letter-spacing="1" fill="{{{{c:ink2}}}}" font-family="{{{{t:_font.mono}}}}">{esc(streak_txt)}</text>
      {marks}{labels}{cells}
      <text x="842" y="313" text-anchor="end" font-size="9" fill="{{{{c:ink3}}}}">{esc(L.get("less", "less"))}</text>
      {legend}
      <text x="940" y="313" font-size="9" fill="{{{{c:ink3}}}}">{esc(L.get("more", "more"))}</text>
      <text x="76" y="346" font-size="10" font-weight="600" letter-spacing="2.2" fill="{{{{c:secondary}}}}">{esc(L.get("languages", "LANGUAGE MIX"))}</text>
      {langbar}
      {langlegend}
      <circle class="live" cx="45" cy="428" r="4" fill="{{{{c:live}}}}"/>
      <text x="58" y="431.5" font-size="9" letter-spacing="1.2" fill="{{{{c:ink3}}}}" font-family="{{{{t:_font.mono}}}}">{esc(L.get("updated", "UPDATED"))} {esc(stamp)}</text>
    </g>
  </g>
  {frame(1000, H)}
</svg>"""


if __name__ == "__main__":
    brand = theme.load_brand()
    brand["_font"] = theme.fonts(brand)
    USER = USER or brand["identity"]["github"]
    theme.render("telemetry", build(brand), brand)
    print("telemetry rendered in both themes")
