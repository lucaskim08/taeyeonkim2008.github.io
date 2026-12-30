"""Check SAT explanations, format the ones that pass, and build the review page.

    python3 check.py

Reads test.csv and explanations.csv. Writes results.csv and index.html.
Uses the signed-in `claude` command line tool, so no API key is needed.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
MODEL = "claude-opus-5-6"
LETTERS = "ABCD"

AFTER_MAIN = r"$\\ \, \\$"   # blank line after the main explanation
AFTER_CHOICE = r"$\\$"       # line break after each wrong choice


# ---------- Step 1: compare the two files with code ----------

def normalize(text):
    """Ignore spacing and curly quotes. Keep case, dashes and all other
    punctuation, because grammar questions test exactly those."""
    text = text.translate(str.maketrans("\u2018\u2019\u201c\u201d", "''\"\""))
    return " ".join(text.split())


def first_difference(a, b):
    """Show the first words that differ, with one word of context."""
    a, b = a.split(), b.split()
    i = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
    start = max(i - 1, 0)
    return " ".join(a[start:i + 2]) or "(end)", " ".join(b[start:i + 2]) or "(end)"


def compare_files(test, expl):
    """Return a one-line reason if the passage or choices don't match, else ''."""
    if expl is None:
        return "No row with this id in explanations.csv."

    ours, theirs = normalize(test["passage"]), normalize(expl["passage"])
    if ours != theirs:
        a, b = first_difference(ours, theirs)
        return f'Passages differ: test.csv has "{a}", explanations.csv has "{b}".'

    ours = {c: normalize(test[f"choice_{c.lower()}"]) for c in LETTERS}
    theirs = {c: normalize(expl[f"choice_{c.lower()}"]) for c in LETTERS}
    missing = [c for c in LETTERS if not theirs[c]]
    if missing:
        return f"Choice {', '.join(missing)} is missing in explanations.csv."
    different = [c for c in LETTERS if ours[c] != theirs[c]]
    if different and sorted(ours.values()) == sorted(theirs.values()):
        return f"Choices {' and '.join(different)} are in a different order in the two files."
    if different:
        c = different[0]
        return f'Choice {c} differs: test.csv has "{ours[c]}", explanations.csv has "{theirs[c]}".'
    return ""


# ---------- Step 2: ask Claude about the explanation ----------

SYSTEM = """You review answer explanations for SAT-style Reading and Writing practice questions before students see them.

You get a passage, a question, four choices, the correct answer from the answer key, and an explanation. Decide whether the explanation is right and supports the correct answer:
- It argues for the answer in the key.
- Everything it says is true: what the passage says, what words mean, and how grammar rules work.
- Its reason for rejecting each wrong choice is sound.

Fail it only for a real error that would mislead a student. Do not fail it for style, length, or because you would have worded it differently.

Give the reason as one plain sentence of at most 25 words that names the specific error. If it passes, leave the reason empty."""

SCHEMA = json.dumps({
    "type": "object",
    "properties": {"verdict": {"type": "string", "enum": ["pass", "fail"]}, "reason": {"type": "string"}},
    "required": ["verdict", "reason"],
    "additionalProperties": False,
})


def ask_claude(test, expl):
    """Return a one-line reason if Claude finds an error, else ''.
    If the check can't run, that is also a reason: nothing passes unchecked."""
    if expl is None:
        return ""
    choices = "\n".join(f"{c}. {test[f'choice_{c.lower()}']}" for c in LETTERS)
    prompt = (f"<passage>\n{test['passage']}\n</passage>\n\n<question>\n{test['question']}\n</question>\n\n"
              f"<choices>\n{choices}\n</choices>\n\n<correct_answer>{test['correct_answer']}</correct_answer>\n\n"
              f"<explanation>\n{expl['explanation']}\n</explanation>")
    command = ["claude", "-p", "--model", MODEL, "--system-prompt", SYSTEM, "--json-schema", SCHEMA,
               "--output-format", "json", "--tools", "", "--strict-mcp-config", "--setting-sources", "",
               "--no-session-persistence"]
    try:
        # Run in an empty folder so Claude sees only this prompt, not the project.
        with tempfile.TemporaryDirectory() as empty:
            run = subprocess.run(command, input=prompt, capture_output=True, text=True, timeout=180, cwd=empty)
        answer = json.loads(run.stdout)["structured_output"]
        if answer["verdict"] == "pass":
            return ""
        return " ".join(answer["reason"].split()) or "Claude failed this explanation without giving a reason."
    except (subprocess.TimeoutExpired, json.JSONDecodeError, KeyError, TypeError) as error:
        return f"Claude check did not run ({type(error).__name__}). Run check.py again."


# ---------- Step 4: format with code ----------

def split_explanation(text, correct):
    """Split into the main explanation and one part per wrong choice.
    Return None if the wrong choices aren't each covered exactly once, in order."""
    main, *parts = re.split(r"\s+(?=Choice [A-D] is incorrect\b)", text.strip())
    covered = [p[len("Choice ")] for p in parts]
    if not main or covered != [c for c in LETTERS if c != correct]:
        return None
    return main, parts


def format_explanation(main, parts):
    # A bare dollar sign (as in "$12") would open math mode, so write it as math.
    main, *parts = [p.replace("$", r"$\$$") for p in (main, *parts)]
    return main + AFTER_MAIN + "".join(p + AFTER_CHOICE for p in parts)


# ---------- Run everything ----------

def check(test, expl):
    code_reason = compare_files(test, expl)
    claude_reason = ask_claude(test, expl)
    formatted = ""
    if not code_reason and not claude_reason:
        pieces = split_explanation(expl["explanation"], test["correct_answer"])
        if pieces:
            formatted = format_explanation(*pieces)
        else:
            code_reason = "The explanation does not cover each wrong choice once, in order."
    found_by = " + ".join(name for name, reason in (("code", code_reason), ("Claude", claude_reason)) if reason)
    return {
        "id": test["id"],
        "status": "flagged" if found_by else "passed",
        "found_by": found_by,
        "reason": " Also: ".join(r for r in (code_reason, claude_reason) if r),
        "formatted_explanation": formatted,
    }


def read(name):
    with open(HERE / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    if not shutil.which("claude"):
        sys.exit("The `claude` command line tool is not installed, so explanations can't be checked.")
    tests = read("test.csv")
    explanations = {row["id"]: row for row in read("explanations.csv")}
    print(f"Checking {len(tests)} questions with {MODEL}...")
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda t: check(t, explanations.get(t["id"])), tests))

    with open(HERE / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    page_rows = [{**t, **r, "explanation": explanations.get(t["id"], {}).get("explanation", "")}
                 for t, r in zip(tests, results)]
    data = json.dumps(page_rows, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "page.html").read_text(encoding="utf-8")
    (HERE / "index.html").write_text(template.replace("/*DATA*/[]", data), encoding="utf-8")

    flagged = [r for r in results if r["status"] == "flagged"]
    for r in flagged:
        print(f"  {r['id']}  [{r['found_by']}]  {r['reason']}")
    print(f"{len(results) - len(flagged)} passed and formatted, {len(flagged)} flagged.")
    print("Wrote results.csv and index.html.")


if __name__ == "__main__":
    main()
