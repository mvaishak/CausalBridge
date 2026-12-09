"""Collect a second, separate reading of each Track A question (one model call each).

    python scripts/collect_second_readings.py TRACES.jsonl[.gz] CONFIG.json OUTPUT.jsonl

The pipeline's --second-reading option makes this same call inside a run. The second
reading depends only on the question, not on the run's own reading, so collecting it
once per question and comparing it with saved runs offline is the same check at a
third of the cost. Questions are taken from the saved traces; nothing else in them,
and no oracle, is shown to the reader. Existing outputs are never overwritten.
"""

import argparse
import gzip
import json
import os
from pathlib import Path

from causalbridge.llm.api_client import APIModel, APIModelConfig, load_model_config
from causalbridge.llm.client import OllamaModel
from causalbridge.llm.parser import parse_json, query_messages_v2
from causalbridge.schemas import Query, RuntimeCase


def read_lines(path: Path):
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("traces", type=Path)
    parser.add_argument("config", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error(f"{args.output} exists; choose a new path")
    config = load_model_config(args.config.read_text(encoding="utf-8"))
    if isinstance(config, APIModelConfig) and not os.environ.get(config.api_key_env, "").strip():
        parser.error(f"Set the {config.api_key_env} environment variable")
    model = APIModel(config) if isinstance(config, APIModelConfig) else OllamaModel(config)
    schema = Query.model_json_schema()
    failed = 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as output:
        for trace in read_lines(args.traces):
            case = RuntimeCase.model_validate(trace["runtime_case"])
            row = dict(case_id=case.case_id, model=config.model, query=None, error=None)
            try:
                generation = model.generate(query_messages_v2(case), schema)
                if generation.status != "complete":
                    raise ValueError(f"generation {generation.status}")
                query = parse_json(generation.text, Query)
                query.bind(case)
                row["query"] = query.model_dump(mode="json")
            except Exception as exc:  # recorded; a failed reading never blocks
                row["error"] = f"{type(exc).__name__}: {exc}"
                failed += 1
            output.write(json.dumps(row) + "\n")
            output.flush()
    print(f"Saved second readings to {args.output}; failed: {failed}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
