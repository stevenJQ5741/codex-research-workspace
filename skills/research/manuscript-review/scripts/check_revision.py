"""Locate changed academic text for review. Stdlib, Python 3.9+."""
import argparse
from collections import Counter
import difflib
import hashlib
import json
from pathlib import Path
import re
import sys

# Allow CJK characters adjacent to a number while excluding ASCII identifiers
# and trailing fragments of decimal numbers. Keep original tokens for review.
NUMBER = re.compile(r"(?<![A-Za-z_\d.．])[+＋−－-]?(?:\d+(?:[.．]\d+)?|[.．]\d+)(?:[eE][+−-]?\d+)?")
UNIT = (
    r"(?:W\s*/\s*[(（]\s*m\s*[·⋅*]?\s*K\s*[)）]"
    r"|W\s*[·⋅*]?\s*m\s*(?:⁻¹|\^?[−-]1)\s*[·⋅*]?\s*K\s*(?:⁻¹|\^?[−-]1)"
    r"|J\s*/\s*m(?:²|\^?2)|N\s*/\s*mm|(?i:wt|vol|mol|mass)\.?\s*[%％]"
    r"|MPa|GPa|kPa|Pa|mm|cm|nm|[uμµ]m|m|kg|mg|g|mL|L|[kM]?Hz|[kM]?W|s|min|h|K|°C|℃|[%％])"
)
QUANTITY = re.compile(NUMBER.pattern + r"[ \t　]*" + UNIT + r"(?![A-Za-z])")
# Standalone technical unit labels, e.g. an axis or table header. Avoid
# flagging arbitrary English single letters as units.
TECH_UNIT = re.compile(r"(?<![A-Za-z_])(?=W\s*[/·⋅*m]|J\s*/|N\s*/|(?i:wt|vol|mol|mass)|[MGk]?Pa)" + UNIT + r"(?![A-Za-z_])")
DIRECTION = re.compile(
    r"(?<![a-z])(?:increas|decreas|enhanc|reduc|improv|declin)(?:e[ds]?|ing)(?![a-z])"
    r"|升高|上升|增加|增强|提升|提高|增大|降低|减弱|减少|减小|下降|下が|上が|増加|低下|減少|向上|増大", re.I
)
SIGNIFICANCE = re.compile(
    r"(?<![a-z])(?:(?:non[- ]?|in)?significant(?:ly)?|significance)(?![a-z])"
    r"|不显著|显著|不顯著|顯著|有意差(?:なし|あり)?|有意|통계적 유의|유의미", re.I
)
BOUNDARY = re.compile(
    r"(?:<=|>=|[<>≤≥≦≧＜＞]|不超过|不低于|不少于|不高于|大于等于|小于等于|大于|小于"
    r"|以上|以下|至少|至多|超过|未満|を超え|より[大小]|미만|이하|이상|초과"
    r"|\b(?:at least|at most|more than|less than|greater than|no more than|no less than|up to)\b)", re.I
)
REFERENCE = re.compile(
    r"\\(?:cite\w*|[Cc]ref|[Ee]qref|ref|label)\*?(?:\[[^\]]*\]){0,2}\{[^}]*\}"
    r"|(?:Fig(?:ure)?\.?|Table|Eq(?:uation)?\.?)\s*\d+(?:[A-Za-z]|\([a-z]\))?"
    r"|[图表式]\s*\d+(?:[A-Za-z]|\([a-z]\))?", re.I
)
MATH = re.compile(
    r"\$\$[\s\S]*?\$\$|(?<!\\)\$(?!\$)(?:\\.|[^$])*?(?<!\\)\$"
    r"|\\\[[\s\S]*?\\\]|\\\([\s\S]*?\\\)"
    r"|\\begin\{(equation\*?|align\*?|gather\*?)\}[\s\S]*?\\end\{\1\}"
)
QUALIFIER = re.compile(
    r"\b(?:may|might|could|possibly|likely|suggests?|indicates?|estimated|"
    r"measured|proves?|demonstrates?)\b|可能|推测|表明|估计|实测|测得|证实|证明", re.I
)
NEGATION_SCOPE = re.compile(
    r"\b(?:not|no|never|without|only|except|neither|nor|unless|cannot|"
    r"(?:ca|does|did|is|was|are|do|wo|could|should|would|must)n['’]t)\b"
    r"|除非|除外|除[^\n，。；]{0,16}外|至少|至多|不|未|无|仅|只", re.I
)
PATTERNS = {
    "number_sequence": NUMBER,
    "quantity_sequence": QUANTITY,
    "technical_units": TECH_UNIT,
    "direction": DIRECTION,
    "significance": SIGNIFICANCE,
    "numeric_bounds": BOUNDARY,
    "references": REFERENCE,
    "math": MATH,
    "qualifiers_and_evidence_terms": QUALIFIER,
    "negation_and_scope": NEGATION_SCOPE,
}


def read_input(path):
    if path.suffix.lower() not in {".txt", ".md", ".tex"}:
        raise ValueError("Supported inputs are UTF-8 .txt, .md and .tex")
    raw = path.read_bytes()
    text = raw.decode("utf-8-sig")
    if "\x00" in text:
        raise ValueError("NUL bytes in text input")
    return raw, text


def blocks(text):
    """Record nonblank line groups, exact offsets and adjacent separators."""
    result = []
    offset, start, start_line = 0, None, None
    for line_number, line in enumerate(text.splitlines(keepends=True), 1):
        if line.strip():
            if start is None:
                start, start_line = offset, line_number
        elif start is not None:
            result.append({"start": start, "end": offset, "line": start_line})
            start = None
        offset += len(line)
    if start is not None:
        result.append({"start": start, "end": len(text), "line": start_line})
    for index, block in enumerate(result):
        previous_end = result[index - 1]["end"] if index else 0
        next_start = result[index + 1]["start"] if index + 1 < len(result) else len(text)
        block.update({
            "paragraph": index + 1,
            "end_line": text.count("\n", 0, max(block["start"], block["end"] - 1)) + 1,
            "text": text[block["start"]:block["end"]],
            "separator_before": text[previous_end:block["start"]],
            "separator_after": text[block["end"]:next_start],
        })
    return result


def text_edits(original, revised):
    """Lossless line diff, including indentation, blank lines and line endings."""
    old_lines, new_lines = original.splitlines(keepends=True), revised.splitlines(keepends=True)
    offsets = []
    for lines in (old_lines, new_lines):
        positions = [0]
        for line in lines:
            positions.append(positions[-1] + len(line))
        offsets.append(positions)
    edits = []
    matcher = difflib.SequenceMatcher(a=old_lines, b=new_lines, autojunk=False)
    for kind, start, end, new_start, new_end in matcher.get_opcodes():
        if kind != "equal":
            edits.append({
                "operation": kind,
                "before": {"start": offsets[0][start], "end": offsets[0][end],
                           "line": start + 1, "text": "".join(old_lines[start:end])},
                "after": {"start": offsets[1][new_start], "end": offsets[1][new_end],
                          "line": new_start + 1, "text": "".join(new_lines[new_start:new_end])},
            })
    return edits


def tokens(pattern, text):
    return [match.group() for match in pattern.finditer(text)]


def changes_in(before, after):
    flags = []
    for name, pattern in PATTERNS.items():
        old, new = tokens(pattern, before), tokens(pattern, after)
        if old != new:
            flags.append({
                "check": name,
                "priority": "high" if name in {
                    "number_sequence", "quantity_sequence", "technical_units", "direction",
                    "significance", "numeric_bounds", "negation_and_scope",
                } else "review",
                "before": old,
                "after": new,
                "same_multiset": Counter(old) == Counter(new),
            })
    return flags


def compare(original, revised, protected=()):
    old_blocks, new_blocks = blocks(original), blocks(revised)
    invalid = [n for n in protected if n < 1 or n > len(old_blocks)]
    if invalid:
        raise ValueError("Protected paragraph outside original input: " + str(invalid))
    matcher = difflib.SequenceMatcher(
        a=[b["text"] for b in old_blocks],
        b=[b["text"] for b in new_blocks],
        autojunk=False,
    )
    changes = []
    for kind, start, end, new_start, new_end in matcher.get_opcodes():
        if kind == "equal":
            continue
        before, after = old_blocks[start:end], new_blocks[new_start:new_end]
        locked = [b["paragraph"] for b in before if b["paragraph"] in protected]
        changes.append({
            "operation": kind,
            "before": before,
            "after": after,
            "protected_original_paragraphs": locked,
            "flags": changes_in(
                "\n\n".join(b["text"] for b in before),
                "\n\n".join(b["text"] for b in after),
            ),
        })
    protection = []
    for number in sorted(set(protected)):
        before = old_blocks[number - 1]
        after = new_blocks[number - 1] if number <= len(new_blocks) else None
        reasons = []
        if len(old_blocks) != len(new_blocks):
            reasons.append("Paragraph count changed; fixed-slot identity requires review")
        if after is None:
            reasons.append("Protected paragraph slot is missing")
        else:
            for key in ("text", "separator_before", "separator_after"):
                if before[key] != after[key]:
                    reasons.append(key + " changed at the protected paragraph slot")
        protection.append({"paragraph": number, "changed": bool(reasons),
                           "reasons": reasons, "before": before, "after": after})
    edits = text_edits(original, revised)
    different = original != revised
    whole_flags = changes_in(original, revised)
    return {
        "status": "review_required" if different else "identical_text",
        "protected_change": any(item["changed"] for item in protection),
        "protected_checks": protection,
        "protection_policy": "Fixed ordinal slots, exact text and adjacent separators; paragraph count changes require review",
        "text_edits": edits,
        "unlocalized_change": different and not edits,
        "changes": changes,
        "whole_text_flags": whole_flags,
        "priority_review": any(f["priority"] == "high" for f in whole_flags) or any(
            f["priority"] == "high" for change in changes for f in change["flags"]
        ),
        "coverage": {
            "method": "Exact changed blank-line blocks and lexical patterns",
            "meaning_verified": False,
            "limitations": [
                "Limited unit, qualifier and evidence-term vocabularies",
                "Unsupported macros, objects and citation styles need review",
                "Entity-value relationships require reading the changed blocks",
                "Protection covers decoded text; input byte hashes are reported separately",
                "Structural edits require review to re-establish protected paragraph identity",
            ],
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    parser.add_argument("revised", type=Path)
    parser.add_argument("--protect-paragraph", type=int, action="append", default=[])
    args = parser.parse_args()
    try:
        before_raw, before = read_input(args.original)
        after_raw, after = read_input(args.revised)
        report = compare(before, after, args.protect_paragraph)
        report["inputs"] = {
            "original": {
                "path": str(args.original.resolve()),
                "sha256": hashlib.sha256(before_raw).hexdigest(),
            },
            "revised": {
                "path": str(args.revised.resolve()),
                "sha256": hashlib.sha256(after_raw).hexdigest(),
            },
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1 if report["status"] == "review_required" else 0
    except (OSError, UnicodeError, ValueError) as error:
        print(json.dumps({"status": "input_error", "error": str(error)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
