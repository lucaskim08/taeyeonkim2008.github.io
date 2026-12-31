"""Compare one or more runs with an answer list. The checker never reads the list.

    python3 score.py planted.csv results.csv
    python3 score.py answers/hard-test.csv hard-test/run1.csv hard-test/run2.csv hard-test/run3.csv
"""
import sys
from collections import defaultdict

from check import read

AWKWARD = "awkward but correct"

answers_file, *run_files = sys.argv[1:] or ["planted.csv", "results.csv"]
answers = {row["id"]: row for row in read(answers_file)}
planted = {i: row["error"] for i, row in answers.items() if row["error"] != AWKWARD}
awkward = {i for i, row in answers.items() if row["error"] == AWKWARD}
runs = [{row["id"]: row for row in read(name)} for name in run_files]

for name, run in zip(run_files, runs):
    unchecked = [i for i, r in run.items() if "not checked" in r["found_by"]]
    flagged = {i for i, r in run.items() if r["status"] == "flagged" and i not in unchecked}
    false_alarms = flagged - set(planted)
    clean = len(run) - len(planted)
    seconds = sorted(float(r["seconds"]) for r in run.values())
    cost = sum(float(r["cost_usd"]) for r in run.values())
    print(f"{name}: caught {len(flagged & set(planted))} of {len(planted)}, "
          f"false alarms {len(false_alarms)} of {clean} ({len(false_alarms & awkward)} of {len(awkward)} awkward), "
          f"not checked {len(unchecked)}")
    print(f"    per question: ${cost / len(run):.4f}, average {sum(seconds) / len(run):.1f} s, "
          f"middle {seconds[len(run) // 2]:.1f} s, slowest {seconds[-1]:.1f} s. Total ${cost:.2f}")

print("\nCaught by type, all runs together")
by_type = defaultdict(lambda: [0, 0])
for i, error in planted.items():
    for run in runs:
        by_type[error][0] += run[i]["status"] == "flagged" and "not checked" not in run[i]["found_by"]
        by_type[error][1] += 1
for error, (caught, total) in by_type.items():
    print(f"    {error}: {caught} of {total}")


def show(title, ids, wanted):
    print(f"\n{title}")
    for i in ids:
        hits = [n for n, run in enumerate(runs, 1) if run[i]["status"] == wanted]
        if hits:
            print(f"  {i}  {answers[i]['error'] if i in answers else 'ordinary'}  (run {', '.join(map(str, hits))})")
            if answers.get(i, {}).get("detail"):
                print(f"      {answers[i]['detail']}")
            for n in hits:
                if runs[n - 1][i]["reason"]:
                    print(f"      run {n}: {runs[n - 1][i]['reason']}")


show("Misses", planted, "passed")
show("False alarms", [i for i in runs[0] if i not in planted], "flagged")
