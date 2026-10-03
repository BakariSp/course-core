"""个人时间记录：从已有的痕迹粗算"我的时间花在哪、agent 跑了多久"。

只读，不写任何数据：
- 学习：data/study.db 里学习者的证据，有动作的那一分钟算 1 分钟
- 和 Claude 对话：~/.claude/projects 下的对话记录。每条消息算 5 分钟；
  同一对话里两条消息相隔 ≤20 分钟，中间整段算在场
- agent：~/.pi/agent/sessions 的 Pi 运行，加上 Claude 自己连续干活的时段
- 提交：course-system、nanoteacher、refactor-kit 的 git log

同一个半小时里又学又聊，在场时间最多算 30 分钟，按比例分给各项。粗估，误差约 ±30%。

用法：
  python journal/measure.py daily               每天：学习、对话、提交
  python journal/measure.py half [起始日 天数]   每半天：在场时间拆成重构 / 学习 / 学习系统，agent 忙了多久
  python journal/measure.py phases [项目]        phases.yaml 里每个阶段：你的时间、并行学习、agent 时间
"""
import collections
import datetime as dt
import glob
import json
import os
import sqlite3
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
HOME = Path.home()
TZ = dt.timedelta(hours=8)
REPOS = {"course-system": "D:/course-system", "nanoteacher": "D:/nanoteacher", "refactor-kit": "D:/refactor-kit"}

# 对话按主题归类：没列出的对话都算「学习系统」（改 course-system 本身）
CHAT_TOPIC = {
    "5adf7cac": "refactor", "00b64479": "refactor", "121a829d": "refactor",
    "730fa82d": "refactor", "43753c48": "refactor", "d829f6f0": "refactor",
    "f1391e96": "learn", "3072bd76": "learn", "7694f1ba": "learn", "a7d10dd3": "learn",
    "d02dad86": "other",
    "0df1e85f": None,  # 5adf7cac 的分叉，内容重复
}
TOPIC_NAME = {"refactor": "重构", "learn": "学习", "system": "学习系统", "other": "其他"}


def local(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(tzinfo=None) + TZ


class Minutes:
    """每 30 分钟一格，记各类活动的分钟数。"""

    def __init__(self):
        self.cells = collections.defaultdict(lambda: collections.defaultdict(float))

    def add(self, lane, start, end):
        t = start
        while t < end:
            slot = t.replace(minute=0 if t.minute < 30 else 30, second=0, microsecond=0)
            stop = min(end, slot + dt.timedelta(minutes=30))
            self.cells[slot][lane] += (stop - t).total_seconds() / 60
            t = stop


def load():
    m = Minutes()
    db = sqlite3.connect(f"file:{ROOT / 'data/study.db'}?mode=ro", uri=True)
    for minute, in db.execute(
            "select distinct substr(ts,1,16) from evidence where actor_type='learner'"):
        t = dt.datetime.fromisoformat(minute)
        m.add("study", t, t + dt.timedelta(minutes=1))

    seen = set()
    for f in glob.glob(str(HOME / ".claude/projects/*/*.jsonl")):
        key = os.path.basename(f)[:8]
        topic = CHAT_TOPIC.get(key, "system")
        if topic is None:
            continue
        said, worked = [], []
        for line in open(f, encoding="utf-8"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if not d.get("timestamp"):
                continue
            t = local(d["timestamp"])
            if d.get("type") == "assistant":
                worked.append(t)
            elif d.get("type") == "user" and not d.get("isMeta"):
                text = d.get("message", {}).get("content")
                if isinstance(text, list):
                    text = " ".join(x.get("text", "") for x in text if x.get("type") == "text")
                if not text or text.startswith("<") or "continued from a previous" in text:
                    continue
                if (t, text[:50]) in seen:
                    continue
                seen.add((t, text[:50]))
                said.append(t)
        said.sort()
        for i, t in enumerate(said):
            gap = t - said[i - 1] if i else None
            start = said[i - 1] if gap and gap <= dt.timedelta(minutes=20) else t - dt.timedelta(minutes=5)
            m.add("chat:" + topic, start, t)
        worked.sort()
        for a, b in zip(worked, worked[1:]):
            if b - a <= dt.timedelta(minutes=5):
                m.add("agent", a, b)

    for f in glob.glob(str(HOME / ".pi/agent/sessions/*/*.jsonl")):
        ts = []
        for line in open(f, encoding="utf-8"):
            try:
                d = json.loads(line)
            except ValueError:
                continue
            if d.get("timestamp"):
                ts.append(local(d["timestamp"]))
        ts.sort()
        for a, b in zip(ts, ts[1:]):
            if b - a <= dt.timedelta(minutes=10):
                m.add("agent", a, b)
    return m


def attention(lanes):
    """一格里你的在场时间（≤30），按比例拆给各类。"""
    you = {k: v for k, v in lanes.items() if k == "study" or k.startswith("chat:")}
    raw = sum(you.values())
    if not raw:
        return {}
    total = min(30, raw)
    return {k: total * v / raw for k, v in you.items()}


def commits(since):
    out = collections.Counter()
    for name, path in REPOS.items():
        log = subprocess.run(["git", "-C", path, "log", "--all", f"--since={since} 00:00",
                              "--date=format:%Y-%m-%d %H:%M", "--pretty=%ad"],
                             capture_output=True, text=True).stdout
        for line in log.splitlines():
            out[(line[:10], name)] += 1
    return out


def daily(m):
    days = collections.defaultdict(collections.Counter)
    for slot, lanes in m.cells.items():
        day = slot.date().isoformat()
        for k, v in attention(lanes).items():
            days[day]["study" if k == "study" else "chat"] += v
        if lanes.get("agent", 0) > 5:
            days[day]["agent"] += 30
    first = min(days)
    c = commits(first)
    print("| 日期 | 学习 | 对话 | agent 忙 | 提交 cs / nt / rk |\n|---|---|---|---|---|")
    for day in sorted(days):
        d = days[day]
        print(f"| {day} | {d['study'] / 60:.1f}h | {d['chat'] / 60:.1f}h | {d['agent'] / 60:.1f}h | "
              f"{c[(day, 'course-system')]} / {c[(day, 'nanoteacher')]} / {c[(day, 'refactor-kit')]} |")


def half(m, start=None, ndays=7):
    ndays = int(ndays)
    start = dt.datetime.fromisoformat(start) if start else dt.datetime.combine(
        dt.date.today() - dt.timedelta(days=ndays - 1), dt.time())
    print("| 半天 | 时段 | 在场 | 重构 | 学习 | 学习系统 | agent 忙 |\n|---|---|---|---|---|---|---|")
    for h in range(ndays * 2):
        a = start + dt.timedelta(hours=12 * h)
        slots = sorted(s for s in m.cells if a <= s < a + dt.timedelta(hours=12))
        tot = collections.Counter()
        busy, active = 0, []
        for s in slots:
            att = attention(m.cells[s])
            if att:
                active.append(s)
            for k, v in att.items():
                tot[k] += v
            busy += 30 if m.cells[s].get("agent", 0) > 5 else 0
        if not active:
            continue
        span = f"{active[0]:%H:%M}–{active[-1] + dt.timedelta(minutes=30):%H:%M}"
        label = f"{a:%m-%d}{'上' if a.hour < 12 else '下'}"
        h_ = lambda k: tot[k] / 60
        print(f"| {label} | {span} | {sum(tot.values()) / 60:.1f}h | {h_('chat:refactor'):.1f} | "
              f"{h_('study') + h_('chat:learn'):.1f} | {h_('chat:system') + h_('chat:other'):.1f} | {busy / 60:.1f}h |")


def phases(m, project=None):
    spec = yaml.safe_load(open(ROOT / "journal/phases.yaml", encoding="utf-8"))
    for name, proj in spec.items():
        if project and name != project:
            continue
        print(f"\n### {name}\n\n| 阶段 | 类型 | 窗口 | 你（重构） | 并行学习 | agent 忙 | 交付 |\n|---|---|---|---|---|---|---|")
        by_kind = collections.Counter()
        for p in proj["phases"]:
            win = you = learn = busy = 0
            for a, b in p["windows"]:
                a, b = (x if isinstance(x, dt.datetime) else dt.datetime.fromisoformat(str(x)) for x in (a, b))
                win += (b - a).total_seconds() / 60
                for s, lanes in m.cells.items():
                    if a <= s < b:
                        att = attention(lanes)
                        you += att.get("chat:refactor", 0)
                        learn += att.get("study", 0) + att.get("chat:learn", 0)
                        busy += 30 if lanes.get("agent", 0) > 5 else 0
            by_kind[p["kind"]] += you
            print(f"| {p['name']} | {p['kind']} | {win / 60:.1f}h | {you / 60:.1f}h | {learn / 60:.1f}h | "
                  f"{busy / 60:.1f}h | {p.get('done', '')} |")
        total = sum(by_kind.values()) or 1
        print("\n你的时间：" + "，".join(f"{k} {v / 60:.1f}h（{v / total:.0%}）" for k, v in by_kind.items()))


if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["daily"]
    sys.stdout.reconfigure(encoding="utf-8")
    m = load()
    {"daily": daily, "half": half, "phases": phases}[cmd](m, *args)
