#!/usr/bin/env python3
"""Run your Challenge 2 or Challenge 3 agent on the practice questions, then score it.
Usually run through practice.py at the top of the repo:

    python practice.py 2
    python practice.py 3 --limit 1

The challenge comes from the folder: challenge_2/ runs agent.py
(SingleAgentResearcher), challenge_3/ runs supervisor.py
(SupervisorOrchestrator, which imports workers.py from the same folder).
Predictions go to .benchmark-cache/predictions_<challenge>.json, then benchmark.py
scores them. Needs GEMINI_API_KEY (a free AI Studio key works).
"""

import argparse
import importlib.util
import json
import os
import subprocess
import sys

KIT = os.path.dirname(os.path.abspath(__file__))
PRACTICE = os.path.join(KIT, "data", "practice_batch.json")
REPO = os.path.dirname(os.path.dirname(KIT))
WEEKS = {
    "challenge_2": ("challenge_2", "agent.py", "SingleAgentResearcher", "Challenge 2 single-agent"),
    "challenge_3": ("challenge_3", "supervisor.py", "SupervisorOrchestrator", "Challenge 3 multi-agent"),
}


def load_class(team_dir, filename, class_name):
    # utils/ comes from this kit; workers.py (Week 3) from the team's own folder.
    for path in (team_dir, KIT):
        if path not in sys.path:
            sys.path.insert(0, path)
    path = os.path.join(team_dir, filename)
    if not os.path.isfile(path):
        sys.exit(f"Error: {path} not found. Restore it from the template repo.")
    spec = importlib.util.spec_from_file_location(filename[:-3], path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("team_dir", help="the challenge_2 or challenge_3 folder")
    parser.add_argument("--data", default=PRACTICE, help="questions to run (default: the 5 practice questions)")
    parser.add_argument("--limit", type=int, default=None, help="run only the first N questions (quick checks)")
    parser.add_argument("--output", default=None, help="where to save predictions (default: .benchmark-cache/predictions_<challenge>.json)")
    parser.add_argument("--challenge", choices=sorted(WEEKS), help="default: the folder's own name")
    parser.add_argument("--no-score", action="store_true", help="save predictions without scoring them")
    args = parser.parse_args()

    team_dir = os.path.abspath(args.team_dir)
    challenge = args.challenge or os.path.basename(team_dir)
    if challenge not in WEEKS:
        sys.exit("Error: give the challenge_2 or challenge_3 folder.")
    week, filename, class_name, label = WEEKS[challenge]
    output = args.output or os.path.join(REPO, ".benchmark-cache", f"predictions_{week}.json")
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)

    with open(args.data, encoding="utf-8") as f:
        data = json.load(f)
    if args.limit:
        data = data[:args.limit]

    agent = load_class(team_dir, filename, class_name)()
    print(f"=== Running {label} ({os.path.basename(team_dir)}) on {len(data)} questions ===")
    predictions = {}
    for idx, item in enumerate(data, 1):
        qid = item["id"]
        print(f"[{idx}/{len(data)}] {qid}...")
        try:
            pred = agent.solve_research_query(item["question"], item["documents"])
            predictions[qid] = pred
            print(f"  -> Answer: {str(pred.get('final_answer'))[:60]}")
            print(f"  -> Citations: {pred.get('supporting_evidence')}")
        except Exception as e:  # keep going so one bad question doesn't lose the rest
            print(f"  -> Error on {qid}: {e}")
            predictions[qid] = {"final_answer": "Error during execution", "supporting_evidence": [],
                                "reasoning_chain": str(e), "confidence": 0.0}

    with open(output, "w", encoding="utf-8") as f:
        json.dump(predictions, f, indent=2)
    print(f"\nSaved predictions to {output}")

    if args.no_score:
        return
    if args.limit:
        print("(Scored on only the questions you ran. The full practice score needs a run without --limit.)")
    cmd = [sys.executable, os.path.join(KIT, "benchmark.py"), "--data", args.data, "--submission", output]
    if args.limit:
        cmd.append("--only-submitted")
    subprocess.run(cmd)
    try:
        from utils.gemini_client import cache_summary
        print(cache_summary())
    except ImportError:
        pass


if __name__ == "__main__":
    main()
