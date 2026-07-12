# CSV Load ranker

>Load Ranker - rank freight loads by true $/mile (deadhead included)

---
## Streamlit UI: top-10 ranked loads

![Screenshot_load_ranker_ui_top_n.png](screenshots/screenshot_load_ranker_ui_top_n.png)

![screenshot_load_ranker_ui_summary.png](screenshots/screenshot_load_ranker_ui_summary.png)

---

## Table of Contents

- [Overview](#overview)
- [Quickstart](#quickstart)
- [Benchmark](#benchmark-pandas-vs-stdlib)
- [Design notes](#design-notes)
- [Screenshots](#screenshots)
- [Future improvements](#future-improvements)

---

## Overview

The program loads, parses and ranks CSV files by \$/mile (true rpm) with filters by equipment,
min \$/mile and origin, shows top N matches, summary and chart per equipment, matches can be downloaded.
CSV file should contain specified keys (such as load_id, origin, dest, equipment, rate, miles, deadhead).
Can be used via streamlit ui or terminal.

*Ranking by true rate per mile (true rpm) means rate/(miles + deadhead).


## Quickstart

Requires Python 3.14+.

```bash
git clone https://github.com/AveEg0/load-ranker.git
cd load-ranker
python -m venv .venv
.venv\Scripts\activate        # Windows; on Linux/Mac: source .venv/bin/activate
pip install -e ".[dev]"

# generate sample data (100_000 loads, ~8% deliberately dirty rows)
python data/generate_data.py
```

**CLI:**

```bash
python -m load_ranker.cli data/loads.csv --equipment flatbed --min-rpm 2.0 --top 5
```

```
Loaded 91955 loads (skipped 8045 as invalid)

Top 5 loads by $/mile:
load_id          origin        dest equipment  rate  miles  deadhead  rpm  true_rpm
 L95907     Atlanta, GA  Dallas, TX   flatbed  3119    920         6 3.39      3.37
 L52313      Denver, CO  Dallas, TX   flatbed  3110    920         9 3.38      3.35
 L22542    Columbus, OH Atlanta, GA   flatbed  2434    720         6 3.38      3.35
 L29000    Columbus, OH Houston, TX   flatbed  3658   1080        13 3.39      3.35
 L49044 Kansas City, MO  Dallas, TX   flatbed  3099    920         5 3.37      3.35

           count  avg_true_rpm  total_revenue
equipment                                    
flatbed        5          3.35          15420
```

**Web UI:**

```bash
streamlit run src/load_ranker/app.py
```

**Tests:**

```bash
pytest
```

**Issues:**
If you're getting "running scripts is disabled" error -  run Set-ExecutionPolicy once, then activate, then retry.

```bash
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser 
.venv\Scripts\activate        # Windows; on Linux/Mac: source .venv/bin/activate
```

And try again:

```bash
streamlit run src/load_ranker/app.py
```

## Benchmark: pandas vs stdlib

The first version of this tool was pure stdlib (`csv` + dicts); it lives in
[`legacy/ranker_stdlib.py`](legacy/ranker_stdlib.py) and doubles as a correctness referee -
both implementations are covered by the same test scenarios.

Timings on 100,000 generated rows (same machine, same data):

| Stage           | stdlib  | pandas  | speedup |
|-----------------|---------|---------|---------|
| parse + clean   | 0.251 s | 0.149 s | 1.7×    |
| compute + rank  | 0.088 s | 0.009 s | ~10×    |
| **total**       | 0.339 s | 0.162 s | 2.1×    |

Takeaways: vectorization delivers ~10× on the compute stage, but parsing dominates
both totals - so the end-to-end win is a more modest 2×. At this scale both versions
are instant; pandas wins on code clarity as much as speed.

*Exact timings may vary

## Design notes

- **Validate at the boundary, trust the core.** All input cleaning happens in
  `load_and_clean` (coerce → drop → filter); downstream functions assume valid data
  and contain no defensive re-checks. Malformed values are handled EAFP-style
  (`errors="coerce"`), business rules (miles > 0) as explicit filters - different
  failure classes, different tools.

- **True $/mile as the headline metric.** Rate divided by loaded miles alone overstates
  a load's value; deadhead miles cost the same fuel and hours. Ranking by
  `rate / (miles + deadhead)`.

- **Library / interface split.** `ranker.py` is pure logic returning DataFrames;
  `cli.py` and `app.py` are thin consumers. The same functions serve the CLI, the
  Streamlit app, and the test suite - and could serve a REST API without changes.

- **Streamlit by design.** The UI is an internal-tool face for demos and quick
  filtering. A customer-facing product would be a separate frontend build (React);
  keeping that out of scope was deliberate.

- **Generated data, honest dirt.** `generate_data.py` injects ~8% broken rows
  (text in numeric fields, zero miles, empty cells) to mirror real broker exports;
  the skipped-row counter is part of the tool's output, not hidden.

## Screenshots

### Load ranker output with the filters

![screenshot_load_ranker_ui_output.png](screenshots/screenshot_load_ranker_ui_output.png)

## Future improvements

In the future: real load-board data via broker exporter, email parsing, per-lane history
