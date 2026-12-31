"""Check SAT explanations, format the ones that pass, and build the review page.

    python3 check.py              the first 20 questions, in this folder
    python3 check.py hard-test    the 100 harder questions

Reads test.csv and explanations.csv in that folder. Writes results.csv and index.html there.
It never opens an answer list: those are read only by score.py.
Uses the signed-in `claude` command line tool, so no API key is needed.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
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
    """Return {"reason", "ran", "seconds", "cost"}. The reason is '' if Claude finds no error."""
    choices = "\n".join(f"{c}. {test[f'choice_{c.lower()}']}" for c in LETTERS)
    prompt = (f"<passage>\n{test['passage']}\n</passage>\n\n<question>\n{test['question']}\n</question>\n\n"
              f"<choices>\n{choices}\n</choices>\n\n<correct_answer>{test['correct_answer']}</correct_answer>\n\n"
              f"<explanation>\n{expl['explanation']}\n</explanation>")
    command = ["claude", "-p", "--model", MODEL, "--system-prompt", SYSTEM, "--json-schema", SCHEMA,
               "--output-format", "json", "--tools", "", "--strict-mcp-config", "--setting-sources", "",
               "--no-session-persistence"]
    start, cost, problem = time.time(), 0.0, ""
    for _ in range(2):  # try once more if a call fails
        try:
            # Run in an empty folder so Claude sees only this prompt, not the project.
            with tempfile.TemporaryDirectory() as empty:
                run = subprocess.run(command, input=prompt, capture_output=True, text=True, timeout=180, cwd=empty)
            reply = json.loads(run.stdout)
            cost += reply.get("total_cost_usd") or 0
            answer = reply["structured_output"]
            reason = "" if answer["verdict"] == "pass" else (
                " ".join(answer["reason"].split()) or "Claude failed this explanation without giving a reason.")
            return {"reason": reason, "ran": True, "seconds": time.time() - start, "cost": cost}
        except (subprocess.TimeoutExpired, json.JSONDecodeError, KeyError, TypeError) as error:
            problem = type(error).__name__
    # Nothing passes unchecked, so a check that can't run is also a reason to flag.
    return {"reason": f"Claude check did not run ({problem}). Run check.py again.", "ran": False,
            "seconds": time.time() - start, "cost": cost}


# ---------- Step 4: format with code ----------

# How an explanation may open its reason for each wrong choice.
OPENING = r"Choice ([A-D]) is (?:incorrect|wrong|not correct) (?:because|since|as) "


def split_explanation(text, correct):
    """Split into the main explanation and {letter: reason} for the wrong choices.
    Return None if the wrong choices aren't each covered exactly once, in order."""
    main, *parts = re.split(rf"\s+(?={OPENING})".replace("([A-D])", "[A-D]"), text.strip())
    reasons = [re.match(OPENING + r"(.+)", p, re.DOTALL).groups() for p in parts]
    if not main or [letter for letter, _ in reasons] != [c for c in LETTERS if c != correct]:
        return None
    return main, dict(reasons)


def choice_labels(test):
    """The choice text to show before each reason, without its closing punctuation.
    If punctuation is all that tells the choices apart, keep it and add quotation marks."""
    full = {c: normalize(test[f"choice_{c.lower()}"]) for c in LETTERS}
    short = {c: text.rstrip(".,;:") for c, text in full.items()}
    if len(set(short.values())) == len(LETTERS):
        return short
    return {c: f'"{text}"' for c, text in full.items()}


def escape_dollars(text):
    """A bare dollar sign would open math mode. Write a whole amount as math, so
    "$1,250" keeps one font and never breaks across lines."""
    def amount(match):
        return r"$\$" + match[1].replace(",", "{,}") + "$" if match[1] else r"$\$$"
    return re.sub(r"\$(\d+(?:,\d{3})*(?:\.\d+)?)?", amount, text)


def format_explanation(test, main, reasons):
    labels = choice_labels(test)
    lines = [f"{c}) {labels[c]}: {reason}" for c, reason in reasons.items()]
    return escape_dollars(main) + AFTER_MAIN + "".join(escape_dollars(line) + AFTER_CHOICE for line in lines)


# ---------- Run everything ----------

def check(test, expl):
    code_reason = compare_files(test, expl)
    claude = ask_claude(test, expl) if expl else {"reason": "", "ran": True, "seconds": 0, "cost": 0}
    formatted = ""
    if not code_reason and not claude["reason"]:
        pieces = split_explanation(expl["explanation"], test["correct_answer"])
        if pieces:
            formatted = format_explanation(test, *pieces)
        else:
            code_reason = "The explanation does not cover each wrong choice once, in order."
    claude_label = "Claude" if claude["ran"] else "not checked"
    found_by = " + ".join(n for n, reason in (("code", code_reason), (claude_label, claude["reason"])) if reason)
    return {
        "id": test["id"],
        "status": "flagged" if found_by else "passed",
        "found_by": found_by,
        "reason": " Also: ".join(r for r in (code_reason, claude["reason"]) if r),
        "formatted_explanation": formatted,
        "seconds": f"{claude['seconds']:.1f}",
        "cost_usd": f"{claude['cost']:.4f}",
    }


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    if not shutil.which("claude"):
        sys.exit("The `claude` command line tool is not installed, so explanations can't be checked.")
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    tests = read(folder / "test.csv")
    explanations = {row["id"]: row for row in read(folder / "explanations.csv")}
    print(f"Checking {len(tests)} questions with {MODEL}...")
    start = time.time()
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda t: check(t, explanations.get(t["id"])), tests))

    with open(folder / "results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    page_rows = [{**t, **r, "explanation": explanations.get(t["id"], {}).get("explanation", "")}
                 for t, r in zip(tests, results)]
    data = json.dumps(page_rows, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE / "page.html").read_text(encoding="utf-8")
    (folder / "index.html").write_text(template.replace("/*DATA*/[]", data), encoding="utf-8")

    flagged = [r for r in results if r["status"] == "flagged"]
    for r in flagged:
        print(f"  {r['id']}  [{r['found_by']}]  {r['reason']}")
    print(f"{len(results) - len(flagged)} passed and formatted, {len(flagged)} flagged.")
    cost = sum(float(r["cost_usd"]) for r in results)
    print(f"{time.time() - start:.0f} seconds in all, ${cost:.2f} at API list prices.")


if __name__ == "__main__":
    main()
