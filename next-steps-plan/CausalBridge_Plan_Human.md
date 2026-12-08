# CausalBridge — Final Report Plan (one page)

**Due Fri Dec 11, end of day. Our target: done Thu Dec 10 night.** Report: at most 4 pages, plain language, one example per section.

## What we learned
- **Track A (questions about a known causal graph).** Only 1 of 29 answerable questions was answered correctly. There are two reasons:
  1. **The prompts and the protocol.** The model gave up before the calculator ran on 23 of the 29.
  2. **Misreading the question, which is the more serious one.** For "Does setting X to 1 increase Y?", the model computed *the chance of Y when X is 1*. The calculator got that number right, and the checker approved it, because the checker compares the answer against the model's own reading of the question. **Nothing checked the reading against the actual question.** The model's reading disagreed with the question on 41 of 50 questions.
- **Track B (which way does cause run, from real data).** The model copied the statistical tool (ANM) every time, and ANM was right only half the time on real pairs (13 right, 13 wrong). The checker confirms that citations are accurate, not that answers are true.

## What we will do
1. **Separate "prompting" from "misreading" in Track A** on ~120 brand-new questions (25 new graphs), some reworded, changing one thing at a time: a better prompt; giving up only after the calculator runs; handing the model the correct reading (to measure what misreading costs). We also rerun the old 50 pilot questions on the stronger model, to see whether it reads them better than the small one.
2. **The question check (built).** It compares the model's reading with the question's own words and stops mismatches. On the old 50 questions it stopped the one wrong answer and blocked no right ones. Those are the questions it was written from, so the new reworded questions are the real test.
3. **Stronger model: `gpt-5.6-luna`**, which Kris set up (Grok as a second model if time). Every run happens 3 times, since answers vary slightly. Nothing runs on the small model or DSMLP; we reuse its saved results. Estimated cost: well under $30.
4. **A new real dataset: Sachs (2005) protein signalling.** Its links were confirmed in the lab, and we have tuned nothing on it.
5. **Write the 4 pages** around one honest claim: what works, what doesn't, and where the limits are.

## Who does what
| Person | Job |
|---|---|
| **Arunima** | All of Track A: code (PR #24), new questions, runs, analysis; test plan; **lead editor** |
| **Vaishak** | Writing and review |
| **Anish** | ANM on Sachs; "why answers go wrong" section |
| **Faizah** | Sachs pairs and their correct directions; scoring; Track B section |
| **Kris** | Model access and keys; Sachs inputs and runs; introduction; reproducibility; final tag |

## Timeline
| Day | Milestone |
|---|---|
| **Tue Dec 8** | Test plan and new questions frozen *before* any run; everyone running models has a key from Kris; start writing |
| **Wed Dec 9** | All core runs done; **results freeze at 11 pm**. Anything unfinished is left out |
| **Thu Dec 10** | Full draft by 6 pm; cut to 4 pages; plain-language pass; tag the code. **Done by night** (Fri = buffer, submit) |

## How we judge success (decided now, before seeing results)
**It worked if** the new setup gets more answerable questions right than the original, with **no more wrong answers** and no answers to questions that can't be answered. **It failed if** wrong answers go up. **It is "inconclusive"** if the difference is 2 questions or fewer. Either way, we report it honestly.

**Decide by Tue noon:** who runs the Track B (Sachs) jobs.
