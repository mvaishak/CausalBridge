# Track A runs on the hosted models

Saved model traces (gzipped JSONL) from `scripts/run_track_a_ladder.sh`. Models: OpenAI `gpt-5.6-luna` (`luna`) and xAI `grok-4.20-0309-non-reasoning` (`grok`). Each setup was run 3 times (`rep1`–`rep3`) because hosted models do not give the same output every time.

- `track-a-pilot/` — steps 1–3: the original 50 pilot questions (10 graphs), setups R0, R2, O1, O2. Complete.
- `track-a/` — step 4: the 150 holdout questions (30 new graphs). **Partial**: only setups that had finished when this was pushed. The rest will be added when the runs finish.

Setups: R0 = old prompt; R2 = new prompt, gives up only after the check and the tool; O1 = R2 plus the correct reading of the question; O2 = R2 with code picking the tool.

Scoring (no model calls):

    python scripts/score_track_a.py ORACLE.jsonl LABEL=artifacts/track-a-hosted/track-a-pilot/grok/rep1/R2.jsonl.gz ...

Pilot oracle: `artifacts/final-delivery/track-a-live/oracle.jsonl`. Holdout oracle: `data/oracle/track_a_holdout_oracle.jsonl` (kept out of git; hashes are in `data/holdout/README.md`).

Known issue: OpenAI sometimes returns replies that do not match the required format, which show up as `execution_error`. Its strict-format mode was off in these runs.
