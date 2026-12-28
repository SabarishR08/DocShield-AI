# DocShield evaluation

[Open the interactive demo](https://sabarishr08.github.io/DocShield-AI/) or download `index.html` and open it locally. All 159 decisions and the 64 synthetic receipt images are embedded. The explorer shows parsed fields for CORD, with no public receipt images or raw model responses.

The CSV, run metadata, summary, per-condition scores, exclusion list and two-page report come from the same completed evaluation. The decision export contains only the fields needed for replay and inspection. Amounts are in integer hundredths of the original currency.

Run `python -m unittest -v` at the repository root to verify the published decisions, coverage and error counts.
