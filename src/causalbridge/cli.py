"""CLI for Workstream C smoke tests and condition-D integration, not A–E scoring."""

import argparse
import json
import os
import sys
from collections import Counter
from pathlib import Path

from causalbridge.demo import demo_runs
from causalbridge.llm.api_client import (
    APIModel,
    APIModelConfig,
    load_model_config,
)
from causalbridge.llm.client import ModelConfig, OllamaModel
from causalbridge.llm.parser import PROMPT_VERSION, PROMPT_VERSIONS
from causalbridge.pipeline import CausalBridge, RunTrace
from causalbridge.schemas import Proposal, Query, RuntimeCase, ToolRequest, ToolResult, Verdict
from causalbridge.tools.engine import CausalEngineBackend
from causalbridge.tools.reference import ReferenceBackend
from causalbridge.verifier.contracts import abstention


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description="CausalBridge")
    commands = root.add_subparsers(dest="command", required=True)
    for command in ("demo", "run"):
        cmd = commands.add_parser(command)
        cmd.add_argument("--output", type=Path, required=True, help="New JSONL trace file")
        cmd.add_argument("--overwrite", action="store_true")
        cmd.add_argument("--backend", choices=("reference", "engine"), default="reference")
        if command == "run":
            cmd.add_argument(
                "--input", type=Path, required=True, help="Runtime cases, one JSON object per line"
            )
            cmd.add_argument("--config", type=Path)
            cmd.add_argument(
                "--benchmark-rows",
                action="store_true",
                help="Project dataset rows onto visible fields",
            )
            cmd.add_argument("--numeric-tolerance", type=float, default=1e-3)
            cmd.add_argument("--sign-tolerance", type=float, default=1e-9)
            cmd.add_argument(
                "--prompt-version",
                choices=PROMPT_VERSIONS,
                default=PROMPT_VERSION,
                help="1.0 = original prompts; 2.0 = Track A fix",
            )
            cmd.add_argument(
                "--abstain-stage",
                choices=("plan", "after_check"),
                default="plan",
                help="plan = stop when the planner abstains (original); "
                "after_check = run the evidence check and tool first",
            )
            cmd.add_argument(
                "--tool-selection",
                choices=("model", "canonical"),
                default="model",
                help="canonical = code picks the tool from the question type (ablation O2)",
            )
            cmd.add_argument(
                "--question-check",
                choices=("record", "enforce"),
                default="record",
                help="Fix 3: compare the parsed query with the question wording. record = "
                "save the result only; enforce = abstain when they disagree",
            )
            cmd.add_argument(
                "--second-reading",
                choices=("off", "record", "enforce"),
                default="off",
                help="Read the question a second time in a separate call and compare. "
                "record = save the result only; enforce = abstain when the readings disagree",
            )
            cmd.add_argument(
                "--second-reading-config",
                type=Path,
                help="Model config for the second reading; default is the main model",
            )
            cmd.add_argument(
                "--answer-mode",
                choices=("tool", "direct"),
                default="tool",
                help="direct = model alone: one call answers from the visible evidence, "
                "no tool and no code evidence check (exploratory baseline)",
            )
            cmd.add_argument(
                "--gold-queries",
                type=Path,
                help="JSONL with case_id and query; skips the parse call (ablation O1). "
                "Only the query field is read.",
            )
    cmd = commands.add_parser(
        "doctor", help="Check hosted-API setup: key present, model listed, cost per call"
    )
    cmd.add_argument("--config", type=Path, required=True, help="Hosted API model config JSON")
    cmd.add_argument(
        "--probe", action="store_true", help="Also make one tiny live structured-output call"
    )
    cmd = commands.add_parser("schemas")
    cmd.add_argument("--output", type=Path, required=True)
    cmd = commands.add_parser("anm-run", help="Save original numeric request, then execute ANM")
    cmd.add_argument("--input", type=Path, required=True, help="JSON: case_id, ab_mapping_id, rows")
    cmd.add_argument("--config", type=Path, help="ANMConfig JSON; default threshold is unset")
    cmd.add_argument("--output", type=Path, required=True, help="New artifact directory")
    return root


def export_schemas(folder: Path) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for name, model in {
        "runtime_case": RuntimeCase,
        "query": Query,
        "proposal": Proposal,
        "tool_request": ToolRequest,
        "tool_result": ToolResult,
        "verdict": Verdict,
        "run_trace": RunTrace,
        "model_config": ModelConfig,
        "api_model_config": APIModelConfig,
    }.items():
        (folder / f"{name}.schema.json").write_text(
            json.dumps(model.model_json_schema(), indent=2) + "\n", encoding="utf-8"
        )


def read_gold_queries(path: Path) -> dict[str, Query]:
    queries = {}
    with path.open(encoding="utf-8") as source:
        for line in source:
            if not line.strip():
                continue
            raw = json.loads(line)
            if not isinstance(raw, dict) or "case_id" not in raw or "query" not in raw:
                raise ValueError("Each gold-query line needs case_id and query")
            if raw["case_id"] in queries:
                raise ValueError("Duplicate case_id in gold queries: " + raw["case_id"])
            if raw["query"] is not None:
                queries[raw["case_id"]] = Query.model_validate(raw["query"])
    return queries


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "schemas":
            export_schemas(args.output)
            print(f"Exported runtime contracts to {args.output}")
            return 0
        if args.command == "doctor":
            from causalbridge.llm.doctor import doctor

            return doctor(args.config, probe=args.probe)
        if args.command == "anm-run":
            from causalbridge.discovery.anm import execute_anm_request
            from causalbridge.discovery.anm_requests import ANMConfig, read_json, save_anm_request

            raw = read_json(args.input)
            if not isinstance(raw, dict) or set(raw) != {"case_id", "ab_mapping_id", "rows"}:
                raise ValueError("ANM input must contain only case_id, ab_mapping_id and rows")
            config = (
                ANMConfig.model_validate(read_json(args.config)) if args.config else ANMConfig()
            )
            save_anm_request(**raw, config=config, directory=args.output)
            result = execute_anm_request(args.output)
            print(result.model_dump_json())
            return 1 if result.status == "error" else 0
        if args.command == "run" and args.input.resolve() == args.output.resolve():
            raise ValueError("Input and output paths must differ")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        counts = Counter()
        with args.output.open("w" if args.overwrite else "x", encoding="utf-8") as output:
            if args.command == "demo":
                backend = CausalEngineBackend() if args.backend == "engine" else ReferenceBackend()
                for trace in demo_runs(backend=backend):
                    output.write(trace.model_dump_json() + "\n")
                    counts[trace.verdict.status] += 1
                    print(
                        f"{trace.runtime_case.case_id}: {trace.verdict.status} / "
                        f"{trace.verdict.response_action} / {trace.verdict.answer}"
                    )
                print("Scripted fixtures only; these are not LLM evaluation results.")
            else:
                config = (
                    load_model_config(args.config.read_text(encoding="utf-8"))
                    if args.config
                    else ModelConfig()
                )
                if (
                    isinstance(config, APIModelConfig)
                    and not os.environ.get(config.api_key_env, "").strip()
                ):
                    raise ValueError(f"Set the {config.api_key_env} environment variable")
                reader = None
                if args.second_reading_config:
                    reader_config = load_model_config(
                        args.second_reading_config.read_text(encoding="utf-8")
                    )
                    if (
                        isinstance(reader_config, APIModelConfig)
                        and not os.environ.get(reader_config.api_key_env, "").strip()
                    ):
                        raise ValueError(
                            f"Set the {reader_config.api_key_env} environment variable"
                        )
                    reader = (
                        APIModel(reader_config)
                        if isinstance(reader_config, APIModelConfig)
                        else OllamaModel(reader_config)
                    )
                bridge = CausalBridge(
                    APIModel(config) if isinstance(config, APIModelConfig) else OllamaModel(config),
                    CausalEngineBackend() if args.backend == "engine" else ReferenceBackend(),
                    numeric_tolerance=args.numeric_tolerance,
                    sign_tolerance=args.sign_tolerance,
                    prompt_version=args.prompt_version,
                    abstain_stage=args.abstain_stage,
                    tool_selection=args.tool_selection,
                    question_check=args.question_check,
                    second_reading=args.second_reading,
                    second_reader=reader,
                    answer_mode=args.answer_mode,
                )
                if args.answer_mode == "direct" and args.gold_queries:
                    raise ValueError(
                        "--answer-mode direct reads the question itself; "
                        "it cannot take --gold-queries"
                    )
                gold = read_gold_queries(args.gold_queries) if args.gold_queries else None
                with args.input.open(encoding="utf-8") as source:
                    for line_number, line in enumerate(source, start=1):
                        if not line.strip():
                            continue
                        try:
                            raw = json.loads(line)
                            case = (
                                RuntimeCase.from_benchmark(raw)
                                if args.benchmark_rows
                                else RuntimeCase.model_validate(raw)
                            )
                            if gold is not None and case.case_id not in gold:
                                raise ValueError("No gold query for case " + case.case_id)
                            trace = bridge.run(case, query=gold[case.case_id] if gold else None)
                            output.write(trace.model_dump_json() + "\n")
                            counts[trace.verdict.status] += 1
                        except (ValueError, TypeError) as exc:
                            verdict = abstention("execution_error", "invalid_input", str(exc))
                            output.write(
                                json.dumps(
                                    {
                                        "schema_version": "1.0",
                                        "input_line": line_number,
                                        "verdict": verdict.model_dump(mode="json"),
                                    }
                                )
                                + "\n"
                            )
                            counts["execution_error"] += 1
                        output.flush()
        print(f"Saved {sum(counts.values())} traces to {args.output}; statuses: {dict(counts)}")
        return 1 if counts["execution_error"] else 0
    except (OSError, ValueError) as exc:
        print(f"causalbridge: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
