"""Regenerate dark_mode.svg / light_mode.svg with live GitHub stats.

Runs daily via GitHub Actions. Stdlib only, no dependencies.
Local run: GITHUB_TOKEN=$(gh auth token) python update_profile.py
"""
import calendar
import html
import json
import os
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone

USER = "FiveHyperion"
BIRTHDAY = None  # e.g. date(2005, 3, 17); None shows the account age instead
JOINED = date(2024, 12, 18)  # account creation, never changes
W = 56  # info column width in characters

# ASCII portrait, one per mode: dense characters mark bright areas on the
# dark card and dark areas on the light card, so both read like the photo
ART_DARK = r"""
                     %#****++=-::--==+#@@
                 @@%+-::.....::---:::::-=*#
               @@%+-:...::.....:-==-::::...:=%
              @*=-.................:::::.....:*@
             #-.-:...:=*###%%#*+++=:......:.:..*@
             .......:*@@@@@@@@@@@@@%*=-::.......#
             ..:--+*%%%@%%####%%%%%@@@@@%%**+:..:
            =..=%@@@%%%%%%%%####%%%%%%%%@@@@#-.:.*
            -..:*%%%%@%@@@@@@@%@@@@@@@@@@@%%*:...*
            :...=%@@%#*#****######****+***#%%+..:%
           @-..:%@#+=---:....:=+=:..:::-----*%-.:@
           @=.-=#**-::--:::.-=*%#::..:---::-=#+:-@@
           *--.:#%##****+==*++@@@+:==++**###+#*.--@
           :=+-+%#+*#%%###%#+@@@@@*=#@@@@@@#**#+=:+
           ::=%*###%#***+=-*%#%%%**#--=***++*++*+:+
            :+++**%%##+-:-*+:.::...:====+*#++==---+
            ---:+###+:.:=*##+=-::--=*#+=--+--=:.--
            --=+=+*+=-=-:--+***+++++-:::=+=:-=**
                 ++==+***=-*##%#%#*+--+#**-.:=@
                 *##*+**#%#***+=+++=+*#*+=...*
                  +*****#%%%%#####%%##**+-..+
                  -+==+*#%@@@@@@@@@@@#*+-::=@
               @@#=+=---=++*####***+=-:::-=*@@@@
             ###@#++++=-:...::........::-=+#=---::-
      +#%%#*#%%%@#******+==--::-------==+*#%-......:::#
:.......:=:..-=+#%#****#####*+****++===+*##@=::.:-:....:.-
..::.--::..:..:#@@%%##**#**++***#*+=-==+*#%@%#=::...:......=#
:*==--=----::..-+#@@%%##**++++++==---=*##%@*-:....::::::.....+
:-::..::------:...-*%@@%#****+++=++++#%@%*-.....::--::::.....:
.:=::::....:::::::..:=#@@@%#********#%%*-.....::---::::....:::
::-::----::............:=*%%#####*###+:.....:---::::....::::::
:--::-------:::.....::....:+#%%%%#*=:...:.:--:::......:---::::
-----:--------:::::.::.......=#%*-......:.::.....::::---::::::
:--------::::--::::::-::..:...::........::...::::::--:::::::::
---:----------::-:::::::::::::.::::::::::::::------:::::::::::
::::::::::::-::::-:-:::..:::::::::::::::::::--::::::::::::::::
:::::::::::::::::::::::..:::::::::::::::.::.::.:::::::::::::::
"""

ART_LIGHT = r"""
                     .:--===++*##***++-..
                 ..:=*##%%%%%###**#####*+=:
               ..:=*#%%###%%%%##*++*#####%%#+:
              .=+*%#%%%%%%%%%%%%%%%######%#%%#-.
             -*%*#%%%#+=--::::-===*#%%%%%%#%#%%=.
             %%%%%%%#=.............:-+*##%%%%%%%:
             %%#**+=:....::--:::::......::-==#%##
            +%%+:...:::::::::--:::::::::....:*%##=
            *%%#=::::......................:=#%%%-
            #%%%+:..:-----==--:---========-::=%%#:
           .*%%#:.-+****##%%%#++*##%###***#*-.*%#.
           .+%#+:-=*##**###%**=:-##%%#***##*+-=##..
           -**%#::-----==++===...+#+++==--:-=--%**.
           #+=*=:-==-::--::-=.....=+-......:==:++#=
           ##+:--:::-====**=:-:.:==-**+=--===+===#+
            #+==--:::-=*#*==#%##%%%#++*+=--++++***=
            ***#+-:-=#%#*-:-=+*##**+--=+**=**+#%**
            **+++==+**+*#**+=======+*###+=+#*+-=
                 +++*+=--+*=:::::-=+*#+---*%#+.
                 ---===-::----++=+++=--==+#%%=
                  +-=----:::::--:-::--==+*#%+
                  *+*+=--:...........:-+*##+.
               ..-+=+#**++=------===+*###*+=....
             ---.-====+*#%%%####%%%%%%##*+=:+***##*
      =-:::--:::.-=======+**###*******+++=-:#%%%%%%###-
#%%%%%%%#*#%%*+=-:----------=======+++++=-:.+######%%%%#%*
%%##%**##%##%##-..::------=====--=++**+=--:.:-+###%%##%%%%%+-
#=+********###%*=-...::--====++++****+--::.-*#%%%%#######%%%%+
#*##%###*#****#%%%*=:..::--====+++++=-:.:-*%%%%%##**#####%%%%#
%#*#####%%%#######%%#+-...:--======--::=*%%%%%##***####%%%####
##*##****###%%%%%##%%%%#+-:::----=---+#%%%%###**####%%%%######
#**##*******###%%%%%##%%%%#+-::::--+#%%%#%#**###%%%%%##***####
*****#***#****########%%%%%%%+::-*%%%%#%#%##%%%%%####***######
#********####**#########%%##%%##%%%%%##%##%%%######**#########
#**##*********###############################******###########
#######################%####################*#################
#######################%%###############%##%##################
"""

# all repos are private: the Actions GITHUB_TOKEN only sees this repo, so the
# stats need a read-only PAT in the ACCESS_TOKEN secret (falls back to GITHUB_TOKEN)
TOKEN = os.environ.get("ACCESS_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""


def gh(url, payload=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode() if payload else None,
        headers={"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"},
    )
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read() or "{}")


def graphql(query, variables=None):
    for attempt in range(3):  # big commit pages sometimes answer 502
        try:
            resp = gh("https://api.github.com/graphql", {"query": query, "variables": variables or {}})
            break
        except urllib.error.HTTPError as e:
            if e.code < 500 or attempt == 2:
                raise
            time.sleep(5)
    if resp.get("errors"):
        raise RuntimeError(resp["errors"])
    return resp["data"]


def age(b, t):
    years = t.year - b.year - ((t.month, t.day) < (b.month, b.day))
    months = (t.month - b.month - (t.day < b.day)) % 12
    if t.day >= b.day:
        days = t.day - b.day
    else:
        pm_year, pm = (t.year, t.month - 1) if t.month > 1 else (t.year - 1, 12)
        days = calendar.monthrange(pm_year, pm)[1] - b.day + t.day
    return years, months, days


def fetch_stats():
    u = graphql(f"""
    query {{
      user(login: "{USER}") {{
        id
        followers {{ totalCount }}
        repositories(first: 100, ownerAffiliations: OWNER) {{
          totalCount
          nodes {{ name stargazerCount isFork }}
        }}
        repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]) {{
          totalCount
        }}
      }}
    }}""")["user"]
    stats = {
        "followers": u["followers"]["totalCount"],
        "repos": u["repositories"]["totalCount"],
        "contributed": u["repositoriesContributedTo"]["totalCount"],
        "stars": sum(n["stargazerCount"] for n in u["repositories"]["nodes"]),
    }
    stats.update(walk([n["name"] for n in u["repositories"]["nodes"] if not n["isFork"]], u["id"]))
    return stats


HISTORY_QUERY = """
query($owner: String!, $name: String!, $id: ID!, $cursor: String) {
  repository(owner: $owner, name: $name) {
    defaultBranchRef { target { ... on Commit {
      history(first: 100, author: {id: $id}, after: $cursor) {
        totalCount
        pageInfo { hasNextPage endCursor }
        nodes { additions deletions parents { totalCount } }
      }
    } } }
  }
}"""

# Lines of Code leave out code that was not written by hand:
# merge commits repeat the diff of the PR they merge, and a single commit
# above this many added lines is an import (SDL3, cppreference, old projects)
MAX_COMMIT_ADD = 20_000


def counts(n):
    return n["parents"]["totalCount"] <= 1 and n["additions"] <= MAX_COMMIT_ADD


def walk(repo_names, user_id):
    # own commits on each default branch: commit count plus lines added/removed.
    # Counted here instead of contributionsCollection, which stays 0 for
    # private repos unless "private contributions" is switched on in the profile.
    commits = add = rem = 0
    for name in repo_names:
        cursor = None
        try:
            while True:
                ref = graphql(HISTORY_QUERY, {"owner": USER, "name": name, "id": user_id, "cursor": cursor})["repository"]["defaultBranchRef"]
                if ref is None:
                    break  # empty repo
                h = ref["target"]["history"]
                if cursor is None:
                    commits += h["totalCount"]
                add += sum(n["additions"] for n in h["nodes"] if counts(n))
                rem += sum(n["deletions"] for n in h["nodes"] if counts(n))
                if not h["pageInfo"]["hasNextPage"]:
                    break
                cursor = h["pageInfo"]["endCursor"]
        except Exception as e:
            print(f"walk {name}: {e}")
    return {"commits": commits, "loc_add": add, "loc_del": rem, "loc": add - rem}


PALETTES = {
    "dark": {"bg": "#0d1117", "border": "#30363d", "art": "#8b949e", "h": "#58a6ff",
             "k": "#ffa657", "v": "#c9d1d9", "d": "#484f58", "g": "#3fb950", "r": "#f85149"},
    "light": {"bg": "#ffffff", "border": "#d0d7de", "art": "#57606a", "h": "#0969da",
              "k": "#953800", "v": "#24292f", "d": "#afb8c1", "g": "#1a7f37", "r": "#cf222e"},
}


def kv(key, val, width=W):
    dots = "." * max(width - len(key) - len(str(val)) - 3, 1)
    return [(f"{key}: ", "k"), (dots + " ", "d"), (str(val), "v")]


def kv2(k1, v1, k2, v2):
    left = kv(k1, v1, 30)
    return left + [(" | ", "d")] + kv(k2, v2, 23)


def rule(title=""):
    label = f"─ {title} " if title else ""
    return [(label, "h"), ("─" * (W - len(label)), "d")]


def uptime():
    if BIRTHDAY:
        y, m, d = age(BIRTHDAY, date.today())
        return kv("Uptime", span(y, m, d))
    return kv("Uptime.GitHub", span(*age(JOINED, date.today())))


def span(y, m, d):
    unit = lambda n, w: f"{n} {w}" + ("" if n == 1 else "s")
    return f"{unit(y, 'year')}, {unit(m, 'month')}, {unit(d, 'day')}"


def info_lines(s):
    n = lambda x: f"{x:,}"
    return [
        [(f"{USER.lower()}@github ", "h"), ("─" * (W - len(USER) - 8), "d")],
        [],
        kv("OS", "Windows, Linux, macOS, Android"),
        uptime(),
        kv("Host", "OSZ IMT"),
        kv("Kernel", "Azubi FI Anwendungsentwicklung"),
        kv("IDE", "Claude Code, OpenCode, VS Code"),
        [],
        kv("Languages.Programming", "Python, C++, C#, Kotlin, JS/TS"),
        kv("Languages.Real", "German, English"),
        kv("Hobbies.Tech", "Gamedev, Real AI Engineering"),
        kv("Hobbies.Life", "Gaming, Table Tennis"),
        [],
        rule("Stack"),
        kv("AI.Local", "Ollama, llama.cpp, LM Studio, ComfyUI"),
        kv("Game.Engines", "Unity, Godot, SDL3, Win32/GDI"),
        kv("Mobile", "Android (Kotlin), React Native"),
        kv("Hardware", "NVIDIA Jetson, PineTime"),
        kv("Tools", "Docker, CMake, Git, PowerShell, Obsidian"),
        [],
        rule("GitHub Stats"),
        kv2("Repos", f"{s['repos']} {{Contributed: {s['contributed']}}}", "Stars", n(s["stars"])),
        kv2("Commits", n(s["commits"]), "Followers", n(s["followers"])),
        [("Lines of Code: ", "k"), (n(s["loc"]), "v"), (" ( ", "d"),
         (n(s["loc_add"]) + "++", "g"), (", ", "d"), (n(s["loc_del"]) + "--", "r"), (" )", "d")],
    ]


WIDTH, HEIGHT = 860, 560


def render(mode, stats):
    p = PALETTES[mode]
    art = ART_DARK if mode == "dark" else ART_LIGHT
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" '
        'font-family="Consolas, Menlo, monospace" font-size="13px">',
        f'<rect x="0.5" y="0.5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="10" fill="{p["bg"]}" stroke="{p["border"]}"/>',
    ]
    for i, line in enumerate(art.strip("\n").split("\n")):
        out.append(f'<text x="22" y="{40 + i * 13}" font-size="10.5px" fill="{p["art"]}" xml:space="preserve">{html.escape(line)}</text>')
    for i, segs in enumerate(info_lines(stats)):
        if not segs:
            continue
        spans = "".join(f'<tspan fill="{p[c]}">{html.escape(t)}</tspan>' for t, c in segs)
        out.append(f'<text x="420" y="{42 + i * 21}" xml:space="preserve">{spans}</text>')
    out.append("</svg>")
    return "\n".join(out)


def selfcheck():
    assert age(date(1989, 1, 15), date(2026, 7, 10)) == (37, 5, 25)
    assert age(date(2000, 3, 31), date(2026, 4, 1)) == (26, 0, 1)
    assert age(date(2000, 1, 1), date(2026, 1, 1)) == (26, 0, 0)
    for line in info_lines({"repos": 0, "contributed": 0, "stars": 0, "commits": 0,
                            "followers": 0, "loc": 0, "loc_add": 0, "loc_del": 0})[:-1]:
        assert len("".join(t for t, _ in line)) <= W, line


if __name__ == "__main__":
    selfcheck()
    stats = fetch_stats()
    print("stats:", stats)
    for mode in PALETTES:
        with open(f"{mode}_mode.svg", "w", encoding="utf-8") as f:
            f.write(render(mode, stats))
    print("wrote dark_mode.svg, light_mode.svg")
