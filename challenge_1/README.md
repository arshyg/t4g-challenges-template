# Challenge 1: Ticket triage

**Your file:** `challenge_1/skill.md`. It's YAML with `name`, `description` and
`instructions`; `instructions` is your prompt.

**Placeholder:** `{tickets}`

Your skill receives a batch of about 75 real customer-support tickets from
EuroChef+, a cooking-video streaming service. Each ticket is one line,
`T<n>: <message>`. Your skill must find the urgent ones.

**Required output** (nothing else):

```
- T4: Charged twice this month and wants the duplicate refunded. Next action: refund the duplicate charge.
- T17: Live session fails with error 503. Next action: escalate to the streaming on-call team.
2 of 75 tickets required urgent action.
```

- One markdown bullet per urgent ticket: its ID, a one-sentence summary
  (under 20 words), and a suggested next action. Mention only that ticket's
  own ID in its bullet.
- Don't list routine tickets.
- Final line: `X of N tickets required urgent action.` where N is the number
  of tickets given and X is the number of bullets you wrote.

**Scoring.** Your skill runs once on each of 3 graded batches (74–76
tickets each, about 16 urgent). Each batch is scored out of 10:

| Part | Weight | What's checked |
|------|-------:|----------------|
| Classification | 60% | +1 for each truly urgent ticket you list, −0.5 for each routine ticket you list, divided by the number of urgent tickets |
| Format | 20% | the last line is the count line (10%), and every other line is a bullet (10%) |
| Count | 20% | X on the count line equals the number of bullets |

Your score is the total across the 3 batches as a percentage. "Urgent" is
defined by the dataset's own labels; `kit/triage/cases/challenge_1/practice_batch.yaml`
has 76 labeled tickets (`ground_truth.urgent_ids_definite`) you can study.
The exact rules are in `kit/triage/graders/grader_challenge_1.py`.

Data: [EuroChef+ Customer Support Messages](https://huggingface.co/datasets/BenTouss/eurochef-cs)
(English tickets only).

## Practice and check

```
python check.py 1                          # free: is skill.md valid?
GEMINI_API_KEY=... python practice.py 1    # score it on the 76 practice tickets
```

Practice uses the free `gemini-3.5-flash`; the leaderboard uses Gemini 3.1 Pro, so scores
can differ. Re-running with nothing changed is free; add `--force` to re-grade anyway.
