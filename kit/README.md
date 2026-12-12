# kit/ (provided code: don't edit)

Everything the practice runner and the submission check need. The official grader uses its
own copy of these files, so changes here won't change your score; they'll only make your
practice results disagree with the leaderboard.

| Folder | For | What's in it |
|---|---|---|
| `triage/` | Challenges 1, 1b | `graders/` (the scoring rules), `pipeline/` (the 1b runner and its scripts), `cases/` (practice tickets), `score_submission.py` |
| `research/` | Challenges 2, 3 | `run.py` (runner), `benchmark.py` (the scorer), `utils/gemini_client.py`, `utils/retrieval.py`, `data/practice_batch.json` |
| `broken_skill/` | Challenge 4 | the broken Concierge skill, 12 labeled practice traces, `practice.py` |
| `orca/` | Challenge 5 | Orca backend and archive, `tool_manifest.json`, `check_server.py`, `run_agent.py`, practice questions, an optional RAG notebook |
| `validate.py` | all | the submission check behind `python check.py` |

Use `python check.py <n>` and `python practice.py <n>` from the top of the repo rather than
running these files directly.
