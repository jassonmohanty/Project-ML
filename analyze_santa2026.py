#!/usr/bin/env python3
"""Clean and analyze the Santa 2026 arithmetic-program archive.

Usage:
    python analyze_santa2026.py archive.zip --output-dir results
"""
import argparse
import json
import zipfile
from collections import Counter
from pathlib import Path

import pandas as pd

VALID_OPS = {"+", "-", "*", "/"}

def parse_program(raw):
    program = json.loads(raw)
    if not isinstance(program, list):
        raise ValueError("program must be a JSON list")
    for i, step in enumerate(program):
        if not (isinstance(step, list) and len(step) == 4):
            raise ValueError(f"step {i}: expected [operator, left, right, destination]")
        op, left, right, dest = step
        if op not in VALID_OPS:
            raise ValueError(f"step {i}: invalid operator {op!r}")
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (left, right, dest)):
            raise ValueError(f"step {i}: register indices must be integers")
        if min(left, right, dest) < 0:
            raise ValueError(f"step {i}: negative register index")
    return program

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("archive", help="Path to archive.zip")
    parser.add_argument("--output-dir", default="results")
    args = parser.parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(args.archive) as zf:
        sources = pd.read_csv(zf.open("sources.csv"))
        submission = pd.read_csv(zf.open("submission.csv"))

    for df in (sources, submission):
        for col in df.select_dtypes(include="object").columns:
            df[col] = df[col].astype(str).str.strip()

    sources = sources.drop_duplicates("id")
    submission = submission.drop_duplicates("id")
    parsed, errors = [], []
    for _, row in submission.iterrows():
        try:
            parsed.append(parse_program(row["program"]))
        except Exception as exc:
            parsed.append(None)
            errors.append({"id": row["id"], "error": str(exc)})

    submission["program_steps"] = [len(p) if p is not None else None for p in parsed]
    submission["program_valid_json_structure"] = [p is not None for p in parsed]
    submission["program_length_chars"] = submission["program"].str.len()
    submission["max_register_index"] = [
        max(max(step[1], step[2], step[3]) for step in p) if p else None
        for p in parsed
    ]

    combined = sources.merge(submission, on="id", how="outer", validate="one_to_one", indicator=True)
    combined["instruction_count_matches"] = combined["instructions"].eq(combined["program_steps"])

    sources.to_csv(out / "sources_clean.csv", index=False)
    submission.to_csv(out / "submission_clean.csv", index=False)
    combined.to_csv(out / "combined_clean.csv", index=False)

    source_summary = sources["source"].value_counts().rename_axis("source").reset_index(name="puzzles")
    source_summary["share_pct"] = (source_summary["puzzles"] / len(sources) * 100).round(2)
    source_summary.to_csv(out / "source_summary.csv", index=False)

    op_counts = Counter()
    for p in parsed:
        if p is not None:
            op_counts.update(step[0] for step in p)
    op_summary = pd.DataFrame(
        [{"operator": op, "count": op_counts[op]} for op in ["+", "-", "*", "/"]]
    )
    op_summary["share_pct"] = (op_summary["count"] / max(sum(op_counts.values()), 1) * 100).round(2)
    op_summary.to_csv(out / "operation_summary.csv", index=False)

    report = [
        "# Santa 2026 dataset analysis",
        f"- Source rows: {len(sources)}",
        f"- Submission rows: {len(submission)}",
        f"- Unique source IDs: {sources['id'].nunique()}",
        f"- Unique submission IDs: {submission['id'].nunique()}",
        f"- Program parse/structure errors: {len(errors)}",
        f"- Instruction count mismatches: {int((~combined['instruction_count_matches']).sum())}",
        f"- Mean instructions: {sources['instructions'].mean():.2f}",
        f"- Median instructions: {sources['instructions'].median():.2f}",
        f"- Minimum/maximum instructions: {sources['instructions'].min()} / {sources['instructions'].max()}",
        "",
        "## Source distribution",
        source_summary.to_string(index=False),
        "",
        "## Operator distribution",
        op_summary.to_string(index=False),
    ]
    (out / "analysis_report.md").write_text("\n".join(report), encoding="utf-8")
    if errors:
        pd.DataFrame(errors).to_csv(out / "program_validation_errors.csv", index=False)
    print("\n".join(report))

if __name__ == "__main__":
    main()
