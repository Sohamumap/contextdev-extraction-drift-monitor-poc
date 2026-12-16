import json
from drift import field_stats, compare, value_changes
d = json.load(open("data/crawls.json"))
mon, tue = field_stats(d["monday"], d["schema"]), field_stats(d["tuesday"], d["schema"])
print("Field health   Monday -> Tuesday")
for f in d["schema"]:
    print(f"  {f:6} fill {mon[f]['fill']:.0%} -> {tue[f]['fill']:.0%}   valid {mon[f]['valid']:.0%} -> {tue[f]['valid']:.0%}")
alerts = compare(mon, tue)
print("\nALERT: extraction drift, page layout likely changed" if alerts else "\nNo drift")
for a in alerts:
    print(f"  {a['field']}.{a['metric']}: {a['before']} -> {a['after']}")
print("\nReal value changes worth notifying a monitor user about:")
valid_tue = [r for r in d["tuesday"] if r["price"].startswith("$")]
for c in value_changes(d["monday"], valid_tue, "sku"):
    print(" ", c)
