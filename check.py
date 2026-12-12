#!/usr/bin/env python3
"""Check a challenge folder the way the grader will. Free: no API key, no model calls,
and none of your code is run.

    python check.py 2              # one challenge: 1, 1b, 2, 3, 4 or 5
    python check.py                # every challenge (untouched templates show as not started)
    python check.py --changed      # only challenges you've edited (what the GitHub check runs)

Exits 1 if a checked challenge isn't ready to be graded.
"""
import os
import subprocess
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(REPO, "kit"))

from validate import validate  # noqa: E402

CHALLENGES = ["challenge_1", "challenge_1b", "challenge_2", "challenge_3", "challenge_4", "challenge_5"]


def challenge_name(arg):
    name = arg.strip().rstrip("/").lower()
    name = name if name.startswith("challenge_") else f"challenge_{name}"
    if name not in CHALLENGES:
        sys.exit(f"Unknown challenge {arg!r}. Use one of: 1, 1b, 2, 3, 4, 5.")
    return name


def changed_challenges():
    """Challenge folders that differ from the repo's first commit (the template)."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True, check=True).stdout
    try:
        first = git("rev-list", "--max-parents=0", "HEAD").split()[0]
        changed = git("diff", "--name-only", first, "HEAD").split()
    except (subprocess.CalledProcessError, FileNotFoundError, IndexError):
        sys.exit("--changed needs a git repo with at least one commit.")
    return [c for c in CHALLENGES if any(path.startswith(c + "/") for path in changed)]


def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return
    if args == ["--changed"]:
        names = changed_challenges()
        if not names:
            print("No challenge folders changed yet; nothing to check.")
            return
    elif args:
        names = [challenge_name(a) for a in args]
    else:
        names = CHALLENGES

    failed = False
    for name in names:
        ok, message = validate(os.path.join(REPO, name), name)
        print(f"{'✓' if ok else '✗'} {name.replace('challenge_', 'Challenge ')}: {message}")
        failed = failed or not ok
    if not args:
        # The overview of every challenge is informational: unstarted templates aren't errors.
        print("\n(Check one challenge, e.g. `python check.py 2`, for a pass/fail exit code.)")
        return
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
