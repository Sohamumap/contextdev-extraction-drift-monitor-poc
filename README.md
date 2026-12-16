# Extraction drift monitor

**An independent proof of concept for Context.dev, built by Soham Umap ([Narrator Systems](https://narrator.systems)).**

> I am not affiliated with Context.dev. I read your public site and launch post, worked out a problem I think you are likely to face as you grow, and built a small working answer to it. Everything here runs on made-up sample data. Nothing comes from your systems.

## What I understand you do

Context.dev offers APIs to scrape, crawl and extract structured data from websites, plus monitors that watch pages for changes.

## The problem I think you face

Structured extraction rarely fails loudly. When a site ships a redesign, the extractor still returns a record for every page, but the price field now says "Add to cart" and the stock field is empty. A customer's pipeline keeps running on bad data for days, and a change monitor may even report hundreds of false changes. The fix is cheap once you notice; the hard part is noticing.

## What this proof of concept does

- Validates every extracted field against its schema type (text, price, URL, integer), separating fields that are empty from fields that are filled with the wrong kind of value.
- Computes per-field fill and validity rates for each crawl and compares them with the previous crawl.
- Raises an alert when a field's health drops sharply, which points to a layout change rather than real data changes.
- Reports genuine value changes only from records that still validate, so monitors do not spam users during a breakage.

## How it works

```mermaid
flowchart TD
    A[Crawl N: extracted records] --> B[Validate each field against schema type]
    B --> C[Per-field fill rate and validity rate]
    P[Crawl N-1 stats] --> D{Big drop in any field?}
    C --> D
    D -->|yes| E[ALERT: extraction drift, likely layout change]
    E --> F[Re-learn selectors or re-prompt extractor]
    D -->|no| G[Diff valid records against N-1]
    G --> H[Notify monitor users of real value changes]
```

## Architecture

```mermaid
flowchart LR
    CR[Crawler] --> EX[Extractor]
    EX --> REC[(Records per crawl)]
    REC --> FS[drift.field_stats]
    FS --> CMP[drift.compare]
    CMP --> AL[Drift alerts to on-call]
    REC --> VC[drift.value_changes]
    VC --> MON[Change monitor notifications]
```

## Run it

Needs Python 3.10 or newer. No other packages are needed except `pytest` for the tests.

```bash
python3 demo.py          # runs the end-to-end demo on the sample data
python3 -m pytest -q     # runs the tests (4 passed)
```

## Demo output

```text
Field health   Monday -> Tuesday
  name   fill 100% -> 100%   valid 100% -> 100%
  price  fill 100% -> 100%   valid 100% -> 25%
  url    fill 100% -> 100%   valid 100% -> 100%
  stock  fill 100% -> 25%   valid 100% -> 25%

ALERT: extraction drift, page layout likely changed
  price.valid: 1.0 -> 0.25
  stock.fill: 1.0 -> 0.25
  stock.valid: 1.0 -> 0.25

Real value changes worth notifying a monitor user about:
  {'key': 'C3', 'changes': {'price': ('$18.00', '$16.00'), 'stock': ('120', '118')}}
```

## What's in the repo

| File | What it does |
|---|---|
| `drift.py` | Type validators, field health stats, drift comparison and value diffs |
| `data/crawls.json` | Two made-up crawls of a shop, before and after a redesign |
| `demo.py` | Flags the redesign and reports the one real price change |
| `tests/` | Tests for validation, drift and value changes |

## What I inferred, and the limits

I inferred this from Context.dev's public scrape, crawl, extract and monitor products. I don't know whether you already track field health per site. The thresholds and types here are simple defaults; in production they'd be learned per site from history.

This is a starting point, sized to show the approach in an afternoon's read, not a finished product. In a real engagement I would build it against your actual stack, data and edge cases.

## Work with me

I'm Soham Umap, founder of [Narrator Systems](https://narrator.systems). I build practical AI agents and automation, and I'd be glad to take this further with your team, whether that means hardening this idea, building something adjacent, or a written review of where your product could improve.

- Website: [narrator.systems](https://narrator.systems)
- GitHub: [@Sohamumap](https://github.com/Sohamumap)
