"""Compare results.csv with the answer key in planted.csv."""
from check import read

planted = {row["id"]: row["error"] for row in read("planted.csv")}
flagged = {row["id"]: row for row in read("results.csv") if row["status"] == "flagged"}
total = len(read("results.csv"))

caught = [i for i in planted if i in flagged]
false_alarms = [i for i in flagged if i not in planted]

print(f"Planted errors caught: {len(caught)} of {len(planted)}")
for i, error in planted.items():
    result = f"caught by {flagged[i]['found_by']}: {flagged[i]['reason']}" if i in flagged else "MISSED"
    print(f"  {i}  {error}\n       {result}")
print(f"False alarms: {len(false_alarms)} of {total - len(planted)} clean questions")
for i in false_alarms:
    print(f"  {i}  [{flagged[i]['found_by']}]  {flagged[i]['reason']}")
