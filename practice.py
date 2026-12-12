#!/usr/bin/env python3
"""Run a challenge on its practice data and score it locally. Nothing here touches the
leaderboard: the official grader uses hidden cases and its own copy of this kit.

    python practice.py 1                 # Challenge 1: your skill on the practice tickets
    python practice.py 1b                # Challenge 1b: your pipeline on the practice tickets
    python practice.py 2                 # Challenge 2: your single agent on 5 practice questions
    python practice.py 3 --limit 1       # Challenge 3: your multi-agent system, first question only
    python practice.py 4                 # Challenge 4: your eval suite on 12 labeled traces
    python practice.py 4 --no-judge      #   ...checks only, no API key or tokens
    python practice.py 5                 # Challenge 5: server check, then the practice questions
    python practice.py 5 "your question" #   ...or one question of your own

Needs GEMINI_API_KEY (a free key from https://aistudio.google.com) except where noted.
Anything after the challenge number is passed on to that challenge's runner; add --help
after the number to see its options, e.g. `python practice.py 2 --help`.
"""
import csv
import os
import shutil
import subprocess
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.join(REPO, "kit")
CACHE = os.path.join(REPO, ".benchmark-cache")
CHALLENGES = ["challenge_1", "challenge_1b", "challenge_2", "challenge_3", "challenge_4", "challenge_5"]
# Practice runs default to the free Flash model; the official run uses Gemini 3.1 Pro.
PRACTICE_MODEL = "gemini-3.5-flash"


def challenge_name(arg):
    name = arg.strip().rstrip("/").lower()
    name = name if name.startswith("challenge_") else f"challenge_{name}"
    if name not in CHALLENGES:
        sys.exit(f"Unknown challenge {arg!r}. Use one of: 1, 1b, 2, 3, 4, 5.")
    return name


def have_key():
    return bool(os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENROUTER_API_KEY"))


def need_key():
    if not have_key():
        sys.exit("GEMINI_API_KEY is not set. Get a free key at https://aistudio.google.com, then:\n"
                 "    export GEMINI_API_KEY=...      (Windows PowerShell: $env:GEMINI_API_KEY=\"...\")")


def need_packages(*modules):
    missing = []
    for module in modules:
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    if missing:
        sys.exit(f"Missing Python package(s): {', '.join(missing)}. Run this once:\n"
                 f"    python -m pip install -r requirements.txt")


def run(script, *args, cwd=None, env=None):
    return subprocess.run([sys.executable, script, *args], cwd=cwd or REPO, env=env).returncode


# ---------------------------------------------------------------- Challenges 1 and 1b


def stage_practice_cases(challenge):
    """Copies of the practice cases without `practice: true`, which the scorer would skip."""
    import yaml
    source = os.path.join(KIT, "triage", "cases", challenge)
    staged = os.path.join(CACHE, challenge, "practice-cases")
    shutil.rmtree(staged, ignore_errors=True)
    os.makedirs(staged)
    for name in sorted(os.listdir(source)):
        if name.endswith(".yaml"):
            with open(os.path.join(source, name), encoding="utf-8") as f:
                case = yaml.safe_load(f)
            case.pop("practice", None)
            with open(os.path.join(staged, name), "w", encoding="utf-8") as f:
                yaml.safe_dump(case, f, sort_keys=False, allow_unicode=True)
    return staged


def print_results(out_dir, team):
    invalid = os.path.join(out_dir, f"{team}.invalid")
    results = os.path.join(out_dir, f"{team}.csv")
    if os.path.exists(invalid):
        with open(invalid, encoding="utf-8") as f:
            print(f"\nYour submission is invalid: {f.read()}")
        return
    if not os.path.exists(results):
        print("\nNo results were produced.")
        return
    with open(results, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    extra = [k for k in (rows[0].keys() if rows else []) if k not in ("case_id", "score", "max_points", "response")]
    total = possible = 0
    print("\n=== Results (practice: doesn't count toward the leaderboard) ===")
    for row in rows:
        score, top = float(row["score"]), float(row["max_points"])
        total, possible = total + score, possible + top
        print(f"  {row['case_id']}: {score:g}/{top:g} ({100 * score / top if top else 0:.1f}%)")
        details = [f"{k} {row[k]}" if k == "calls" else f"{k} {100 * float(row[k]):.1f}%" for k in extra if row.get(k)]
        if details:
            print("    " + " · ".join(details))
        if extra and row.get("response"):
            print("\n" + "\n".join("    " + line for line in row["response"].splitlines()) + "\n")
    print("  ------------------------")
    print(f"  Total: {total:g}/{possible:g} ({100 * total / possible if possible else 0:.1f}%)\n")


def practice_triage(challenge, extra):
    need_packages("yaml", "openai")
    need_key()
    env = dict(os.environ)
    if env.get("GEMINI_API_KEY") and not env.get("BENCHMARK_MODEL"):
        env["BENCHMARK_MODEL"] = PRACTICE_MODEL
    team_dir = os.path.join(REPO, challenge)
    out_dir = os.path.join(CACHE, challenge, "results")
    submission = ["--pipeline", team_dir] if challenge == "challenge_1b" else ["--skill", os.path.join(team_dir, "skill.md")]
    print(f"\nRunning your {'pipeline' if challenge == 'challenge_1b' else 'skill'} on the practice tickets...\n")
    code = run(os.path.join(KIT, "triage", "score_submission.py"), *submission,
               "--cases", stage_practice_cases(challenge), "--out", out_dir, *extra,
               cwd=os.path.join(KIT, "triage"), env=env)
    if code:
        return code
    print_results(out_dir, challenge)
    traces = os.path.join(out_dir, f"{challenge}.traces")
    if challenge == "challenge_1b" and os.path.isdir(traces):
        print(f"Traces (read these, not just the score): {os.path.relpath(traces)}/\n")
    return 0


# ---------------------------------------------------------------- Challenges 2 to 5


def practice_research(challenge, extra):
    if not have_key():
        print("Note: GEMINI_API_KEY isn't set, so the agent gets simulated answers and the score means nothing.\n")
    return run(os.path.join(KIT, "research", "run.py"), os.path.join(REPO, challenge), *extra)


def practice_broken_skill(extra):
    if "--no-judge" not in extra:
        if not have_key():
            print("Note: GEMINI_API_KEY isn't set, so only your three checks run (same as --no-judge).\n")
        else:
            need_packages("openai")
    return run(os.path.join(KIT, "broken_skill", "practice.py"), os.path.join(REPO, "challenge_4"), *extra)


def practice_orca(extra):
    if sys.version_info < (3, 10):
        sys.exit("Challenge 5 needs Python 3.10 or newer (the mcp package requires it).")
    need_packages("mcp", "openai")
    team = os.path.join(REPO, "challenge_5")
    orca = os.path.join(KIT, "orca")
    if "--help" not in extra and "-h" not in extra:
        code = run(os.path.join(orca, "check_server.py"), team)
        if code:
            return code
        if not have_key():
            print("\nServer OK. Set GEMINI_API_KEY to also run your skill on the practice questions.")
            return 0
        print()
    asks_question = any(not a.startswith("-") for a in extra)
    if not asks_question and "--practice" not in extra:
        extra = ["--practice", *extra]
    return run(os.path.join(orca, "run_agent.py"), team, *extra)


def main():
    sys.stdout.reconfigure(line_buffering=True)  # keep our notes in order with the runners' output
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__.strip())
        sys.exit(0 if len(sys.argv) >= 2 else 2)
    challenge, extra = challenge_name(sys.argv[1]), sys.argv[2:]
    if challenge in ("challenge_1", "challenge_1b"):
        code = practice_triage(challenge, extra)
    elif challenge in ("challenge_2", "challenge_3"):
        code = practice_research(challenge, extra)
    elif challenge == "challenge_4":
        code = practice_broken_skill(extra)
    else:
        code = practice_orca(extra)
    sys.exit(code)


if __name__ == "__main__":
    main()
