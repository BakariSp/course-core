"""把 agents/tutor-prep/evals/known-bad-prose.yaml 里学习者批注过的讲解交给备课评审模型，看能不能找出那些句子（D-074）。

改了 reviewer.md 或 rubric.md 之后跑一次。每个用例取当时那次运行的 review_input.md，把开头的评分标准换成要测的版本，整份评一次。
结果打印到终端，评审的输入和原始回复留在 data/runs/prep-review-replay/<时间>/。会调用评审模型，有费用。

    python scripts/replay_prep_review.py [--env-root D:/course-system] [--prompts-root <旧版本的检出>]

--env-root：local.env、agents/_pi 和 data/runs 所在的仓库（在 worktree 里跑时指向主目录）。
--prompts-root：从哪个仓库读评审的 prompt 和 rubric（默认本仓库；指向旧版本的检出可以对比改前改后）。用例总是读本仓库的。
"""
import argparse
import re
import sys
import time
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from studykit.adapters.pi import PiRuntime  # noqa: E402
from studykit.domain.harness import parse_review  # noqa: E402

BRIEF = "# 助教拿到的简报"


def with_rubric(review_input: str, rubric: str) -> str:
    """把评审输入开头的评分标准换成要测的版本（其余原样）。"""
    i = review_input.index(BRIEF)
    return "# 评分标准\n\n" + rubric + "\n\n" + review_input[i:]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--env-root", type=Path, default=ROOT)
    ap.add_argument("--prompts-root", type=Path, default=ROOT, help="从哪个仓库读 reviewer.md 和 rubric.md（和旧版本对比用）")
    args = ap.parse_args()
    agent = args.prompts_root.resolve() / "agents" / "tutor-prep"
    spec = yaml.safe_load((agent / "agent.yaml").read_text(encoding="utf-8"))
    system = (agent / spec["review"]["prompt"]).read_text(encoding="utf-8")
    rubric = (agent / spec["eval"]["rubric"]).read_text(encoding="utf-8")
    cases = yaml.safe_load((ROOT / "agents" / "tutor-prep" / "evals" / "known-bad-prose.yaml").read_text(encoding="utf-8"))["cases"]
    env = args.env_root.resolve()
    runtime = PiRuntime(env / "agents" / "_pi" / "env_bridge.ts", env / "agents" / "_pi" / "home", env / "local.env", root=env)
    out_dir = ROOT / "data" / "runs" / "prep-review-replay" / time.strftime("%Y%m%d-%H%M%S")
    ok_all, cost = True, 0.0
    for i, case in enumerate(cases):
        ws = out_dir / f"case{i}"
        ws.mkdir(parents=True)
        src = (env / "data" / "runs" / "tutor-prep" / case["run"] / "review_input.md").read_text(encoding="utf-8")
        missing = [q["text"] for q in case["quotes"] if q["text"] not in src]
        if missing:
            print(f"BAD {case['from']}  用例的原句在评审输入里找不到：{missing}")
            ok_all = False
            continue
        (ws / "review_input.md").write_text(with_rubric(src, rubric), encoding="utf-8")
        reply = runtime.complete(spec["review"]["model"], system, ws / "review_input.md", ws, 600)
        cost += reply.cost_usd
        (ws / "reply.txt").write_text(reply.text, encoding="utf-8")
        addresses = set(re.findall(r"^## (/\S*)", src, re.MULTILINE)) | {""}
        found = [f for f in parse_review(reply.text, addresses)
                 if f.address.startswith(case["address"]) and f.what.startswith("[concise]")]
        hits = [q["text"] for q in case["quotes"] if any(q["text"] in f.what for f in found)]
        blocks = [f for f in found if f.severity == "block"]
        ok = len(hits) >= case["min_hits"] and not blocks
        ok_all &= ok
        print(f"{'OK ' if ok else 'BAD'} {case['from']}  找到 {len(hits)}/{len(case['quotes'])}（至少 {case['min_hits']}）"
              f"{'；有 block（应当只是 warn）' if blocks else ''}")
        for q in case["quotes"]:
            print(f"    {'✓' if q['text'] in hits else '·'} {q['text']}：{q['why']}")
        others = [f for f in found if not any(q["text"] in f.what for q in case["quotes"])]
        for f in others:
            print(f"    + 另外报的 [{f.severity}] {f.what[:160]}")
    print(f"\n{'全部符合' if ok_all else '有不符合的'}；费用 ${cost:.4f}；记录在 {out_dir}")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
