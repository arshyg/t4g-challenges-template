# T4G GenAI Challenges

Your team's repo for every challenge this term. Each challenge has its own folder: edit the
files in it, test them on your laptop, and push. A grader runs once a day, scores what's on
your `main` branch against hidden test cases, and updates the leaderboard.

| # | Challenge | Folder | You edit |
|---|---|---|---|
| 1 | Ticket triage | [`challenge_1/`](challenge_1/) | `skill.md` |
| 2 | Single-agent research synthesis | [`challenge_2/`](challenge_2/) | `agent.py` |
| 3 | Multi-agent research synthesis | [`challenge_3/`](challenge_3/) | `supervisor.py`, `workers.py` |
| 4 | The broken skill | [`challenge_4/`](challenge_4/) | `eval_suite.py`, `optimized_skill.md` |
| 5 | Orca Lite (MCP server + skill) | [`challenge_5/`](challenge_5/) | `mcp_server.py`, `skill.md` |
| 1b | *Extra credit:* ticket triage pipeline | [`challenge_1b/`](challenge_1b/) | `pipeline.yaml` and its skills |

Each folder's `README.md` explains the task, the scoring and how to practice.

## Setup (once)

You need **Python 3.10 or newer** and **git**.

```
git clone <your team repo URL>
cd <repo folder>
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
```

Get a free Gemini API key at [Google AI Studio](https://aistudio.google.com) (Get API key →
Create API key) and set it in your terminal each session:

```
export GEMINI_API_KEY=...          # Windows PowerShell: $env:GEMINI_API_KEY="..."
```

**Never commit your key** or paste it into a file in this repo.

## Work on a challenge

```
python check.py 2                  # free: is challenge_2 ready to be graded?
python practice.py 2               # run it on the practice data and score it
python practice.py 2 --help        # that challenge's extra options
python check.py                    # status of every challenge
```

`check.py` reads your files without running them and needs no key. `practice.py` runs
your work on practice data using the free `gemini-3.5-flash`. The leaderboard uses hidden
cases and Gemini 3.1 Pro, so expect your official score to differ somewhat. Practice
results are cached, so re-running unchanged work costs nothing.

## Turn it in

**Commit and push to `main`. That's the submission.**

```
git add challenge_2/
git commit -m "Challenge 2: verification loop"
git push
```

- Every push runs `check.py` on the challenges you've changed. You'll see a ✓ or ✗ next to
  your commit on GitHub (and an email if it fails). A ✗ means the grader can't score that
  challenge yet: open the failed run to see why.
- The grader runs once a day and scores the latest commit on `main` for every challenge.
  Your best score so far is what counts.
- After a challenge's deadline, the grader uses your last commit **before** the deadline
  for that challenge. Commits after it don't change your score.
- Only the files listed in the table above are graded (plus an optional `reflection.md` or
  `diagnosis.md` where the challenge asks for one). The grader uses its own copy of `kit/`,
  so changing anything in `kit/` won't change your score.
- Your repo is private to your team and the instructors.

## Layout

```
challenge_*/        your work, one folder per challenge (plus its README)
check.py            submission check (free)
practice.py         practice runner
kit/                provided code and practice data; don't edit (the grader uses its own copy)
  triage/           Challenges 1 and 1b: graders, pipeline runner, practice tickets
  research/         Challenges 2 and 3: runner, scorer, Gemini client, practice questions
  broken_skill/     Challenge 4: the broken skill, practice traces, practice runner
  orca/             Challenge 5: Orca backend, archive, tool manifest, server check, agent runner
```

## Getting updates

If the instructors fix something in the starter code, they'll open a pull request in your
repo. Merge it to pick up the fix.

## Troubleshooting

| Problem | Fix |
|---|---|
| `Missing Python package(s)` | Activate your venv, then `python -m pip install -r requirements.txt` |
| `GEMINI_API_KEY is not set` | `export GEMINI_API_KEY=...` in the same terminal you run from |
| `Please pass a valid API key` or `401` | Create a new key in AI Studio and use that one |
| `429 ... limit: 0` | That model isn't on the free tier; leave `BENCHMARK_MODEL` and `GEMINI_MODEL` unset |
| `429` mentioning a daily limit | Your key is done for today; continue tomorrow |
| `503 ... high demand` | Google is busy; wait a minute and run again |
