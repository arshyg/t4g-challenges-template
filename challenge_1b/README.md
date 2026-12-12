# Challenge 1b (extra credit): Ticket triage pipeline

Turn your Challenge 1 skill into a pipeline of small skills. It triages
150 mixed-language tickets (English, French, Dutch and German), routes each
urgent one to a team, and stays within **20 model calls per batch**.

**Your folder:** `challenge_1b/`. Edit the files in place.

| File | Placeholders | Must return |
|---|---|---|
| `triage.md` | `{tickets}` | one `T<n> \| summary \| next action` line per urgent ticket (summary under 20 words, in English), or `NONE` |
| `checker.md` | `{tickets}`, `{triage_output}` | `PASS`, or `FAIL` then one `- T<n> ...` line per disputed ticket |
| `router.md` | `{urgent_tickets}` | one `T<n> \| team` line per ticket; team is `billing`, `technical`, `account` or `other` |
| `normalize.md` (optional) | `{tickets}` | the same `T<n>: <text>` lines, same IDs, same order |

`pipeline.yaml` wires them together, with the steps in this order (only
`normalize` is optional):

```yaml
name: TriagePipeline
steps:
  - split: {chunk_size: 50}                         # 10-150 tickets per chunk
  - triage: triage.md
  - verify: {checker: checker.md, max_retries: 1}   # 1-2
  - route: router.md
  - render_report
```

The worst case is chunks × 2 × (max_retries + 1) + 1 calls, plus one per
chunk if you use `normalize`, and it must be 20 or fewer. The provided
`check_triage` script checks every triage reply's format before your
checker sees it. `render_report` writes the final report and the count
line. Tickets your checker still disputes after the last retry go to a
"Needs review" list instead of being guessed. The runner is in
`kit/triage/pipeline/`.

**Scoring.** Your pipeline runs once on each of 3 hidden batches of 150
tickets (30 urgent each). Each batch is scored out of 100:

| Part | Weight | What's checked |
|------|-------:|----------------|
| Classification | 50% | +1 each urgent ticket listed, +0.5 each urgent ticket sent to review, −0.5 each routine ticket listed, −0.1 each routine ticket sent to review; divided by the number of urgent tickets, floored at 0 |
| Routing | 25% | share of the truly urgent tickets you listed that went to a team the ticket's labels accept |
| Efficiency | 15% | full credit at 8 calls or fewer, falling linearly to 0 at 20 |
| Contract compliance | 10% | share of your skills' output lines that matched their format on the first try |

`kit/triage/cases/challenge_1b/practice.yaml` has 150 labeled tickets
(`ground_truth.urgent_ids` and `ground_truth.teams`). The practice run
prints each part's score and writes a readable trace per batch: read it,
since retries, violations and dropped lines are where points leak. The
exact rules are in `kit/triage/graders/grader_challenge_1b.py`.

## Practice and check

```
python check.py 1b                          # free: files, step order, placeholders, call budget
GEMINI_API_KEY=... python practice.py 1b    # run it on the 150 practice tickets
```

The practice run prints each part's score and the path to a readable trace per batch.

### Troubleshooting

| Error | Fix |
|---|---|
| `401 ACCESS_TOKEN_TYPE_UNSUPPORTED` | Create a new key in AI Studio and use that |
| `429 ... limit: 0` | That model isn't on the free tier; leave `BENCHMARK_MODEL` unset or use `gemini-3.5-flash` |
| `503 ... high demand` | Google is busy; wait a minute and run again |

Never commit your API key or paste it into a file in the repo.
