"""把 agents/quiz-maker/evals/known-bad.yaml 里的真实题目交给单元题评审模型，看判得对不对（D-073）。

改了 reviewer.md 或 rubric.md 之后跑一次。每道题单独评一次；简报是已发布课程的 outcomes（只读打开 data/study.db）加课程定义里这个单元的标题和学习者的要求。
结果打印到终端，评审的输入和原始回复留在 data/runs/quiz-review-replay/<时间>/。会调用评审模型，有费用。

    python scripts/replay_quiz_review.py [--env-root D:/course-system]

--env-root：local.env 和 agents/_pi 所在的仓库（在 worktree 里跑时指向主目录）。
--prompts-root：从哪个仓库读评审的 prompt 和 rubric（默认本仓库；指向旧版本的检出可以对比改前改后）。用例总是读本仓库的。
"""
import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studykit.adapters.pi import PiRuntime  # noqa: E402
from studykit.domain.harness import parse_review  # noqa: E402


def outcomes(db: Path, unit: str) -> list[str]:
    """已发布课程的 outcomes（只读打开学习数据库）。"""
    if not db.exists():
        return []
    con = sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)
    try:
        row = con.execute("select body from plan_version where unit = ? order by rowid desc limit 1", (unit,)).fetchone()
    finally:
        con.close()
    return (json.loads(row[0]).get("outcomes") or []) if row else []


def unit_brief(unit: str, db: Path) -> str:
    goals = [f"{i}. {o}" for i, o in enumerate(outcomes(db, unit), 1)]
    head = "## 学完这个单元应该能做到（课程的 outcomes）\n\n" + ("\n".join(goals) or "（没有找到）") + "\n\n## 课程定义\n\n"
    course = yaml.safe_load((ROOT / "progress" / "course.yaml").read_text(encoding="utf-8"))
    for topic in course.get("subjects") or []:
        for u in topic.get("units") or []:
            if isinstance(u, dict) and u.get("id") == unit:
                lines = [f"- 单元：{unit} {u.get('title', '')}"] + [f"- 学习者的要求：{r}" for r in u.get("requests") or []]
                return head + "\n".join(lines)
    return head + f"- 单元：{unit}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env-root", type=Path, default=ROOT)
    ap.add_argument("--prompts-root", type=Path, default=ROOT, help="从哪个仓库读 reviewer.md 和 rubric.md（和旧版本对比用）")
    args = ap.parse_args()
    agent = args.prompts_root.resolve() / "agents" / "quiz-maker"
    spec = yaml.safe_load((agent / "agent.yaml").read_text(encoding="utf-8"))
    system = (agent / spec["review"]["prompt"]).read_text(encoding="utf-8")
    rubric = (agent / spec["eval"]["rubric"]).read_text(encoding="utf-8")
    cases = yaml.safe_load((ROOT / "agents" / "quiz-maker" / "evals" / "known-bad.yaml").read_text(encoding="utf-8"))["cases"]
    env = args.env_root.resolve()
    runtime = PiRuntime(env / "agents" / "_pi" / "env_bridge.ts", env / "agents" / "_pi" / "home", env / "local.env", root=env)
    out_dir = ROOT / "data" / "runs" / "quiz-review-replay" / f"{time.strftime('%Y%m%d-%H%M%S')}-{agent.parent.parent.name}"
    ok_all, cost = True, 0.0
    for i, case in enumerate(cases):
        ws = out_dir / f"case{i}"
        ws.mkdir(parents=True)
        q = case["question"]
        (ws / "review_input.md").write_text("\n\n".join([
            "# 评分标准\n\n" + rubric,
            "# 出题人拿到的简报\n\n" + unit_brief(case["unit"], env / "data" / "study.db") + "\n\n（回放：只给你这一道题，整套的分布不用评。）",
            "# 单元题（按地址）\n\n## /questions/0\n\n```json\n" + json.dumps(q, ensure_ascii=False, indent=1) + "\n```"]),
            encoding="utf-8")
        reply = runtime.complete(spec["review"]["model"], system, ws / "review_input.md", ws, 600)
        cost += reply.cost_usd
        (ws / "reply.txt").write_text(reply.text, encoding="utf-8")
        found = [f for f in parse_review(reply.text, {"/questions/0"}) if f.address == "/questions/0"]
        blocks = [f for f in found if f.severity == "block"]
        expect = case["expect"]
        if expect == "no_block":
            ok = not blocks
        else:
            ok = any(f.severity == expect["severity"] and f.what.startswith(f"[{expect['rubric']}]") for f in found)
        ok_all &= ok
        print(f"{'OK ' if ok else 'BAD'} {case['from']}  期望 {expect}  评审：" +
              ("；".join(f"[{f.severity}] {f.what}" for f in found) or "没有发现"))
    print(f"\n{'全部符合' if ok_all else '有不符合的'}；费用 ${cost:.4f}；记录在 {out_dir}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
