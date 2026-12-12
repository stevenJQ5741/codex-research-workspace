"""Summarize one complete unittest combined log; retain the source for diagnosis."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

RUN = re.compile(r"^Ran (\d+) tests? in ([\d.]+)s$")
END = re.compile(r"^(OK|FAILED)(?: \(([^)]*)\))?$")
CASE = re.compile(r"^(FAIL|ERROR): (.+)$")
WARNING = re.compile(r"\b\w*Warning\b|警告", re.I)
EXCEPTION = re.compile(r"^[\w.]*(?:Error|Exception|Failure):")


def summarize(text, return_code=None, truncated=False, min_tests=1):
    if min_tests < 1:
        raise ValueError("min_tests must be at least 1")
    lines = text.splitlines()
    runs, endings, cases, warnings, exceptions = [], [], [], [], []
    for line_number, line in enumerate(lines, 1):
        entry = {"line": line_number, "text": line}
        run = RUN.fullmatch(line.strip())
        end = END.fullmatch(line.strip())
        if run:
            runs.append({"line": line_number, "tests": int(run[1]), "seconds": float(run[2])})
        if end:
            endings.append({"line": line_number, "result": end[1], "details": end[2] or ""})
        if CASE.fullmatch(line):
            cases.append(entry)
        if WARNING.search(line):
            warnings.append(entry)
        if EXCEPTION.match(line):
            exceptions.append(entry)
    reasons = []
    if truncated:
        reasons.append("Caller marked the capture as truncated")
    if return_code is None:
        reasons.append("Process return code was not supplied")
    if len(runs) != 1 or len(endings) != 1:
        reasons.append("Expected one unittest run and one terminal result")
    counts = {}
    if len(runs) == 1 and len(endings) == 1:
        run, end = runs[0], endings[0]
        if run["line"] >= end["line"]:
            reasons.append("Terminal result precedes the run summary")
        last_nonempty = max((n for n, line in enumerate(lines, 1) if line.strip()), default=0)
        if end["line"] != last_nonempty:
            reasons.append("Content follows the terminal result")
        if end["details"]:
            for part in end["details"].split(", "):
                count = re.fullmatch(r"(failures|errors|skipped|expected failures|unexpected successes)=(\d+)", part)
                if not count:
                    reasons.append("Unrecognized terminal detail")
                else:
                    counts[count[1]] = int(count[2])
        for name, header in (("failures", "FAIL:"), ("errors", "ERROR:")):
            actual = sum(case["text"].startswith(header) for case in cases)
            if actual != counts.get(name, 0):
                reasons.append(name + " count disagrees with captured case headers")
        if end["result"] == "OK":
            if return_code not in (None, 0) or cases or exceptions:
                reasons.append("Success result conflicts with the process or diagnostics")
            if any(counts.get(key, 0) for key in ("failures", "errors", "unexpected successes")):
                reasons.append("Success result conflicts with terminal counts")
        elif return_code == 0:
            reasons.append("Failure result conflicts with process return code")
    status = "unknown"
    if not reasons:
        status = "passed" if endings[0]["result"] == "OK" else "failed"
        if status == "passed" and runs[0]["tests"] < min_tests:
            status = "insufficient_tests"
            reasons.append("Observed test count is below the required minimum")
        elif status == "passed" and counts.get("skipped", 0):
            status = "passed_with_skips"
    return {
        "status": status,
        "return_code": return_code,
        "tests": runs[0]["tests"] if len(runs) == 1 else None,
        "minimum_tests": min_tests,
        "counts": counts,
        "run_summaries": runs,
        "terminal_results": endings,
        "cases": cases,
        "exception_lines": exceptions,
        "warning_lines": warnings,
        "first_diagnostic_line": min(
            (entry["line"] for entry in cases + exceptions), default=None
        ),
        "reasons": reasons,
        "coverage": "One unittest text run; source lines are 1-based. Read full tracebacks in the original.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path, help="Saved stdout and stderr combined in capture order")
    parser.add_argument("--return-code", type=int)
    parser.add_argument("--truncated", action="store_true")
    parser.add_argument("--min-tests", type=int, default=1)
    args = parser.parse_args()
    try:
        raw = args.log.read_bytes()
        report = summarize(raw.decode("utf-8-sig"), args.return_code, args.truncated, args.min_tests)
        report["source"] = {
            "path": str(args.log.resolve()),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "bytes": len(raw),
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return {"passed": 0, "passed_with_skips": 0, "failed": 1, "unknown": 2,
                "insufficient_tests": 2}[report["status"]]
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "input_error", "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
