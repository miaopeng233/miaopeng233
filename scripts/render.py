"""Render assets/terminal.svg for the profile README.

Stdlib only. Run daily by .github/workflows/refresh.yml:
- pulls the past-year contribution total from the GitHub GraphQL API (GITHUB_TOKEN),
- picks today's line from FORTUNES,
- writes an animated, theme-aware SVG.
"""
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

LOGIN = "miaopeng233"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "terminal.svg"

FORTUNES = [
    "能跑就别动它。除非它是你昨天写的。",
    "最好的配置，是忘了它存在的那种。",
    "先让它工作，再让它优雅，最后让它安静。",
    "今天的 bug，是昨天的我留给今天的我的谜题。",
    "所有临时方案，都有成为永久方案的梦想。",
    "日志写得好，半夜睡得着。",
    "删掉的代码，从来不会出 bug。",
    "自动化的尽头，是给自动化写自动化。",
    "家里的服务器又多活了一天。",
    "终端开着，咖啡热着，一切正常。",
    "如果它需要说明书，那就再改简单一点。",
    "写给明天的自己：变量名请认真起。",
    "备份不是做没做，是恢复过没有。",
    "重启能解决的问题，先别写文档。",
    "一个人的 homelab，也是一座城市。",
    "让机器多干点，让人多睡点。",
    "读完文档再动手，能省一个晚上。",
    "最安全的密钥，是没有被提交过的那把。",
    "今天也在给 Agent 找活干。",
    "简单的东西，最难做对。",
    "CI 绿了，才算说话算数。",
    "把重复三遍的事情，交给脚本。",
    "没有监控的服务，只是在碰运气。",
    "慢一点，想清楚，再快起来。",
    "worked on my machine —— 那就让每台机器都是 my machine。",
    "提交信息也是写给人看的。",
    "离线可用，是一种温柔。",
    "小而稳，胜过大而全。",
    "明天再优化。今天先能用。",
    "不确定的事，写个测试问问它。",
]

FS = 15
ASCII_W, CJK_W = 9.0, 15.0
LH = 27
X0, Y0 = 4, 26
TYPE = 0.065
W = 860


def text_width(s):
    return sum(CJK_W if ord(c) > 0x2E80 else ASCII_W for c in s)


def contributions():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        return None
    q = '{user(login:"%s"){contributionsCollection{contributionCalendar{totalContributions}}}}' % LOGIN
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": q}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-render"},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    except Exception:
        return None


def session(today, total):
    days = (today - dt.date(2019, 12, 23)).days
    fortune = FORTUNES[today.toordinal() % len(FORTUNES)]
    count = f"{total} 次贡献，大部分发生在你看不见的地方" if total else "很多次，大部分发生在你看不见的地方"
    return [
        ("whoami", [("苗朋", "hl"), (" · miaopeng233", "o")]),
        ("ls ~/projects", [("ls: 无法打开 '~/projects'：权限不够", "o")]),
        ("git log --since='1 year' | wc -l", [(count, "o")]),
        ("uptime", [(f"在 GitHub 上第 {days} 天", "o")]),
        ("fortune", [(fortune, "f")]),
    ]


def render(today, total):
    prompt = "~ $ "
    parts, clips = [], []
    t, y = 0.4, Y0
    for n, (cmd, out) in enumerate(session(today, total), 1):
        px = X0 + text_width(prompt)
        steps = ";".join(f"{text_width(cmd[:i]):.1f}" for i in range(len(cmd) + 1))
        dur = TYPE * (len(cmd) + 1)
        clips.append(
            f'<clipPath id="c{n}"><rect x="{px}" y="{y - FS - 4}" height="{LH}" width="0">'
            f'<animate attributeName="width" values="{steps}" calcMode="discrete" '
            f'begin="{t + 0.2:.2f}s" dur="{dur:.2f}s" fill="freeze"/></rect></clipPath>'
        )
        parts.append(
            f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>'
            f'<text x="{X0}" y="{y}" class="p">{escape(prompt)}</text>'
            f'<text x="{px}" y="{y}" class="c" clip-path="url(#c{n})">{escape(cmd)}</text></g>'
        )
        t += 0.2 + dur + 0.3
        y += LH
        spans = "".join(f'<tspan class="{cls}">{escape(s)}</tspan>' for s, cls in out)
        parts.append(
            f'<text x="{X0}" y="{y}" opacity="0">{spans}'
            f'<set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/></text>'
        )
        y += LH + 8
        t += 0.45
    cx = X0 + text_width(prompt)
    parts.append(
        f'<g opacity="0"><set attributeName="opacity" to="1" begin="{t:.2f}s" fill="freeze"/>'
        f'<text x="{X0}" y="{y}" class="p">{escape(prompt)}</text>'
        f'<rect x="{cx}" y="{y - FS + 1}" width="9" height="{FS + 3}" class="cur">'
        f'<animate attributeName="opacity" values="1;1;0;0" keyTimes="0;0.5;0.5;1" '
        f'dur="1.1s" begin="{t:.2f}s" repeatCount="indefinite"/></rect></g>'
    )
    h = y + 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" role="img" aria-label="~ $ whoami → 苗朋">
<style>
  text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"Liberation Mono","Microsoft YaHei","PingFang SC",monospace;font-size:{FS}px}}
  .p{{fill:#1a7f37}} .c{{fill:#1f2328;font-weight:600}} .o{{fill:#59636e}} .hl{{fill:#1f2328;font-weight:700}} .f{{fill:#9a6700}} .cur{{fill:#1a7f37}}
  @media (prefers-color-scheme: dark) {{
    .p{{fill:#3fb950}} .c{{fill:#f0f6fc}} .o{{fill:#9198a1}} .hl{{fill:#f0f6fc}} .f{{fill:#d29922}} .cur{{fill:#3fb950}}
  }}
</style>
<defs>{"".join(clips)}</defs>
{chr(10).join(parts)}
</svg>
'''


if __name__ == "__main__":
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).date()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(render(today, contributions()), encoding="utf-8")
    print("wrote", OUT)
