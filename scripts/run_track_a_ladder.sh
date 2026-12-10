#!/usr/bin/env bash
# Track A runs on the hosted models: change one setting per rung.
#
#   scripts/run_track_a_ladder.sh MODEL INPUT.jsonl GOLD_QUERIES.jsonl OUTPUT_DIR [RUNG ...]
#
# MODEL is luna (configs/track-a-gpt-5.6-luna.json, needs OPENAI_API_KEY) or
# grok (configs/track-a-grok-4.20.json, needs XAI_API_KEY). luna-strict is luna with
# OpenAI's strict format mode on (configs/track-a-gpt-5.6-luna-strict.json).
# INPUT is benchmark rows (projected with --benchmark-rows). GOLD_QUERIES is the
# evaluator file with case_id and query; only O1 reads it, and only its query field.
# With no RUNG arguments all four core rungs run: R0 R2 O1 O2. Extras: R1, D0.
#
#   R0  original prompt (1.0), give up at planning   -> step 1: same test, new model
#   R1  prompt 2.0, give up at planning               -> the prompt wording alone
#   R2  prompt 2.0, give up only after check + tool   -> step 2: better prompting
#   O1  R2 + the correct reading handed to the model  -> step 3: cost of misreading
#   O2  R2 + code picks the tool from the reading     -> step 3: right reading, wrong tool
#   D0  model alone: one call answers from the visible evidence, no tool and no code
#       evidence check (--answer-mode direct). Exploratory, added after the step-4 freeze.
#
# Hosted models do not repeat exactly, so run each rung three times into separate
# OUTPUT_DIRs (e.g. runs/track-a-pilot/luna/rep1 .. rep3) and report the spread.
# Every rung records the Fix 3 question check (--question-check record), so
# scripts/replay_question_check.py scores each rung with and without it, no extra calls.
# Set SECOND_READER to also record a second, separate reading of each question
# (--second-reading record): "same" uses the run's own model, or name another model
# (luna, luna-strict, grok). Scored with and without enforcing it, no extra calls.
# Recommended: SECOND_READER=luna-strict. A model re-reading its own question tends to
# repeat its misreading; a weaker reader blocks correct answers (step 4 results).
# Existing outputs are never overwritten.
set -euo pipefail
cd "$(dirname "$0")/.."

if [[ $# -lt 4 ]]; then
  sed -n '2,33p' "$0"
  exit 2
fi
model=$1 input=$2 gold=$3 out=$4
shift 4
config_for() {
  case $1 in
    luna) echo configs/track-a-gpt-5.6-luna.json ;;
    grok) echo configs/track-a-grok-4.20.json ;;
    luna-strict) echo configs/track-a-gpt-5.6-luna-strict.json ;;
    *) echo "MODEL must be luna, luna-strict or grok, not: $1" >&2; exit 2 ;;
  esac
}
config=$(config_for "$model")
reading=()
case ${SECOND_READER:-} in
  "") ;;
  same) reading=(--second-reading record) ;;
  *) reading=(--second-reading record --second-reading-config "$(config_for "$SECOND_READER")") ;;
esac
rungs=("$@")
[[ ${#rungs[@]} -eq 0 ]] && rungs=(R0 R2 O1 O2)
mkdir -p "$out"

v2=(--prompt-version 2.0 --abstain-stage after_check)
cb() { if command -v uv >/dev/null; then uv run --extra anm causalbridge "$@"; else causalbridge "$@"; fi; }

for rung in "${rungs[@]}"; do
  if [[ -e "$out/$rung.jsonl" ]]; then
    echo "$out/$rung.jsonl exists; not overwriting" >&2; continue
  fi
  case $rung in
    R0) args=(--prompt-version 1.0 --abstain-stage plan) ;;
    R1) args=(--prompt-version 2.0 --abstain-stage plan) ;;
    R2) args=("${v2[@]}") ;;
    O1) args=("${v2[@]}" --gold-queries "$gold") ;;
    O2) args=("${v2[@]}" --tool-selection canonical) ;;
    D0) args=(--prompt-version 2.0 --answer-mode direct) ;;
    *) echo "Unknown rung: $rung" >&2; exit 2 ;;
  esac
  echo "== $model $rung: ${args[*]}"
  # A run that ends with execution_error rows exits 1; keep going and record it.
  extra=(${reading[@]+"${reading[@]}"})
  [[ $rung == D0 ]] && extra=()  # direct mode takes no second reading
  cb run --benchmark-rows --input "$input" --output "$out/$rung.jsonl" --config "$config" \
    "${args[@]}" --question-check record ${extra[@]+"${extra[@]}"} \
    | tee "$out/$rung.console.log" || echo "$rung exited with status $?" | tee -a "$out/$rung.console.log"
done
