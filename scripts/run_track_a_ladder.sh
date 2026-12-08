#!/usr/bin/env bash
# Track A ablation ladder on the hosted model: change one setting per rung.
#
#   scripts/run_track_a_ladder.sh INPUT.jsonl GOLD_QUERIES.jsonl OUTPUT_DIR [RUNG ...]
#
# INPUT is benchmark rows (projected with --benchmark-rows). GOLD_QUERIES is the
# evaluator file with case_id and query; only O1 reads it, and only its query field.
# With no RUNG arguments the core rungs run: R0 R2 O1. Extras: R1 O2 G2.
#
#   R0  original prompt (1.0), give up at planning      -> baseline
#   R1  prompt 2.0, give up at planning                  -> prompt alone
#   R2  prompt 2.0, give up only after check + tool      -> R2 - R0 = cost of prompting
#   O1  R2 + the correct reading handed to the model     -> O1 - R2 = cost of misreading
#   O2  R2 + code picks the tool from the question type
#   G2  R2 on Grok (second model)
#
# R*/O* use configs/track-a-gpt-5.6-luna.json (needs OPENAI_API_KEY); G2 uses
# configs/track-a-grok-4.20.json (needs XAI_API_KEY). Hosted models do not repeat exactly,
# so run each rung three times into separate OUTPUT_DIRs (e.g. runs/r1, runs/r2, runs/r3)
# and report the spread.
# Every rung records the Fix 3 question check (--question-check record), so
# scripts/replay_question_check.py scores each rung with and without it, no extra calls.
# Existing outputs are never overwritten.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# -lt 3 ]]; then
  sed -n '2,23p' "$0"
  exit 2
fi
input=$1 gold=$2 out=$3
shift 3
rungs=("$@")
[[ ${#rungs[@]} -eq 0 ]] && rungs=(R0 R2 O1)
mkdir -p "$out"

luna=configs/track-a-gpt-5.6-luna.json
grok=configs/track-a-grok-4.20.json
v2=(--prompt-version 2.0 --abstain-stage after_check)
cb() { if command -v uv >/dev/null; then uv run --extra anm causalbridge "$@"; else causalbridge "$@"; fi; }

for rung in "${rungs[@]}"; do
  if [[ -e "$out/$rung.jsonl" ]]; then
    echo "$out/$rung.jsonl exists; not overwriting" >&2; continue
  fi
  case $rung in
    R0) args=(--config "$luna" --prompt-version 1.0 --abstain-stage plan) ;;
    R1) args=(--config "$luna" --prompt-version 2.0 --abstain-stage plan) ;;
    R2) args=(--config "$luna" "${v2[@]}") ;;
    O1) args=(--config "$luna" "${v2[@]}" --gold-queries "$gold") ;;
    O2) args=(--config "$luna" "${v2[@]}" --tool-selection canonical) ;;
    G2) args=(--config "$grok" "${v2[@]}") ;;
    *) echo "Unknown rung: $rung" >&2; exit 2 ;;
  esac
  echo "== $rung: ${args[*]}"
  # A run that ends with execution_error rows exits 1; keep going and record it.
  cb run --benchmark-rows --input "$input" --output "$out/$rung.jsonl" "${args[@]}" \
    --question-check record \
    | tee "$out/$rung.console.log" || echo "$rung exited with status $?" | tee -a "$out/$rung.console.log"
done
