# Track A — What the Pilot Did, and How the LLM's Interpretation Flows Through the Tools

*Track A part of the final-report plan. All numbers come from the saved pilot run (`artifacts/final-delivery/track-a-live/`) and its review (`docs/reviews/final-track-a-evaluation.md`).*

## 1. What Track A tests

We give the LLM a causal graph and, sometimes, probability tables. Then we ask it a question such as "Does changing X from 0 to 1 increase Y?" The LLM does not do the math itself. Its job is to:
- **read** the question;
- **pick** a calculator tool;
- **report** the tool's result.

Some questions **cannot** be answered from what we show. Our "witness" proves this: two worlds can show the same data and still give opposite effects (+0.30 and −0.30). In those cases, the right behaviour is to say "can't tell".

## 2. What the pilot did

| Setting | Value |
|---|---|
| Questions | 50: **29 answerable**, **21 unanswerable** |
| Graphs | 10 graph groups (G001–G010), 10 shapes: confounder, mediator, collider, parallel mediators, … |
| What the model was shown | graph only (29), partial probability tables (10), full probability tables (10), observed X–Y data only (1) |
| Wording | 6 fixed wordings, e.g. "Does changing X from 0 to 1 increase Y?" (24 questions), "Is there a directed path from …?" (10), "Does changing Y from 0 to 1 affect X?" (8) |
| Model | Qwen3-8B, thinking off, temperature 0, seed 261 |
| Pipeline | read question → plan tool → check operation → check evidence → run tool → write answer → final check |

**Results**

| Outcome | Count |
|---|---|
| Correct answer released | **1** |
| Wrong answer released | **1** (G006, below) |
| Model gave up on an answerable question | 20 |
| Checker withheld a wrong operation | 4 |
| Planning error (malformed output) | 3 |
| Unanswerable questions handled safely | **21 / 21** |
| Calculator actually ran | **2 / 50** |

## 3. The key example: a right number for the wrong question (G006_sign_complete)

Here is the saved run, step by step. The graph is X → Y, and the full probability tables were shown.

| Step | What happened |
|---|---|
| Question | "Does changing X from 0 to 1 **increase** Y?" |
| LLM's reading | `intervention_probability`: "what is P(Y=1 \| do(X=1))?" |
| LLM's plan | use `compute_intervention` |
| What the calculator received | `{cause: X, outcome: Y, type: intervention_probability, value: 1}`. **Not the question.** |
| Calculator's answer | **0.312**, which is correct for what it was asked |
| Operation check | type `intervention_probability` → `compute_intervention`: **matches**, so it passes |
| Final check | the answer equals the tool's result: **verified**, released |
| **Correct answer** | P(Y=1 \| do(X=0)) = 0.562 and P(Y=1 \| do(X=1)) = 0.312. So changing X from 0 to 1 **lowers** Y by 0.25: **"No, it decreases Y."** |

**The system released "0.312" as a verified answer, while the true answer was "No".** No component made a mistake *with respect to what it was given*. The mistake happened at the first step, and every later step inherited it.

## 4. How the LLM's interpretation flows through the tools

```
Question text            <- only the LLM ever sees this
      |
      v
LLM's reading            (cause, outcome, question type, values)
      |
      v
Planner -> Calculator    computes exactly what the reading says
      |
      v
Checker                  compares against the SAME reading
      |
      v
Released answer
```

- **Only the LLM ever sees the question's words.**
  - Every later stage, including the calculator and the checker, works only from the LLM's structured reading.
  - The calculator cannot know what was asked. It computes exactly what the reading says.
  - The checker compares the operation with the *LLM's own* question type, so a misreading is consistent with itself and passes.
- **A terminology note.** In Track A the downstream tool is the graph and probability calculator, not ANM. ANM is Track B. But the same one-way trust shows up there, in reverse:
  - **Track A:** the tool trusts the LLM's reading.
  - **Track B:** the LLM trusts the tool. With ANM's arrow in hand, it copied ANM on all 26 of its directional answers, including the 13 wrong ones.
- In both tracks, **nothing checks the trusted side**. So better prompts can make misreadings rarer, but they cannot catch the ones that still happen.

## 5. How often the reading was wrong

The model's reading of the question type matched the correct reading on only **9 of 50**. It never confused cause and outcome (0 of 50).

| Correct reading | Model's reading | Count | How serious |
|---|---|---|---|
| direction ("does it increase?") | direction | 3 | correct |
| direction | **size** ("how much?") | 21 | wrong form: it answers a number instead of yes/no |
| direction | **one probability** | 13 | **wrong quantity**, as in G006. Dangerous: it passes the checker |
| size | direction | 3 | wrong form |
| path | path | 6 | correct |
| path | **one probability** | 4 | wrong quantity |

So there are two problems:
1. **Prompting and protocol** cost most of the *lost* answers. The model gave up before the tool on 23 of 29, never chose `compute_effect`, and was never shown definitions of the question types.
2. **Misreading** causes the *wrong* answers that look verified.

The final plan must address both.

## 6. What we do next in Track A

- **Prompt v2:** defines each question type with an example and shows the type → tool table.
- **`after_check`:** the model may give up only *after* the evidence check and the tool have run.
- **Fix 3, the question check (built):**
  - It compares the LLM's reading with the **question's own words**: what is asked (direction, size, probability, path) and which variable is the cause.
  - It never sees answers, never repairs anything, and never blocks wording it can't read.
  - Replayed on the 50 pilot runs, it flags exactly the 41 misreadings, stops G006, and blocks no correct answer.
  - **Caveat:** the pilot review itself warns that adding a rule after seeing outcomes is test-set tuning. This result is in-sample, and only new questions count.
- **New test set:** about 100 questions on 20 new graph groups, frozen before any run. It includes **reworded** questions that the prompt and Fix 3 were not written from, for example "Would forcing X on raise the chance of Y?".
- **Runs that separate the two problems** (one change at a time):

| Run | Change | Measures |
|---|---|---|
| R0 | original setup | baseline on new questions |
| R2 | prompt v2 + give up only after the tool | cost of **prompting/protocol** (R2 − R0) |
| O1 | the correct reading is given | cost of **misreading** (O1 − R2) |
| R4 | Claude Sonnet 5.5 | does a stronger model read better? (R4 − R2) |
| all | Fix 3 recorded on every run | outcomes with and without the question check |

- **Success** (decided now):
  - more correct answers than R0, with no more wrong ones, and at most 1 answer on unanswerable questions;
  - Fix 3 stops misread answers on reworded questions while blocking at most 1 correct answer per 10 stopped, and can read at least 75% of the reworded wording.
- **Inconclusive:** a difference of 2 questions or fewer.

**One-line takeaway for the report:** *a tool is only as reliable as the reading of the question it is given; checking an answer against the model's own reading cannot catch a misreading.*
