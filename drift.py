"""Extraction drift monitor: catches a site redesign that silently breaks structured extraction.

For each crawl, every extracted record is validated against the schema. Per-field fill
rates and type-validity rates are compared with the previous crawl; a big drop means the
page changed and the extractor is now returning empty or wrong values.
"""
import re

TYPES = {
    "str": lambda v: isinstance(v, str) and v.strip() != "",
    "price": lambda v: isinstance(v, str) and re.fullmatch(r"[$€£]\s?\d[\d,]*(\.\d{2})?", v.strip()) is not None,
    "url": lambda v: isinstance(v, str) and v.startswith(("http://", "https://")),
    "int": lambda v: isinstance(v, int) or (isinstance(v, str) and v.isdigit()),
}


def field_stats(records, schema):
    n = max(1, len(records))
    stats = {}
    for f, t in schema.items():
        filled = [r.get(f) for r in records if r.get(f) not in (None, "")]
        valid = [v for v in filled if TYPES[t](v)]
        stats[f] = {"fill": len(filled) / n, "valid": len(valid) / n}
    return stats


def compare(prev, cur, drop=0.2):
    alerts = []
    for f in cur:
        for k in ("fill", "valid"):
            d = prev[f][k] - cur[f][k]
            if d >= drop:
                alerts.append({"field": f, "metric": k, "before": round(prev[f][k], 2), "after": round(cur[f][k], 2)})
    return alerts


def value_changes(prev_records, cur_records, key):
    """Records whose values changed between crawls (for change monitors)."""
    p = {r[key]: r for r in prev_records}
    out = []
    for r in cur_records:
        old = p.get(r[key])
        if old:
            diff = {k: (old.get(k), r.get(k)) for k in r if old.get(k) != r.get(k)}
            if diff:
                out.append({"key": r[key], "changes": diff})
    return out
