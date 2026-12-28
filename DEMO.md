# Try DocShield AI

[Open the interactive demo](https://sabarishr08.github.io/DocShield-AI/) · [Watch the walkthrough](https://sabarishr08.github.io/DocShield-AI/watch.html) · [Read the narration script](DEMO_SCRIPT.md)

1. Open [two conflicting totals](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-conflict&policy=agreement). Both readings return ₹807.30. Switch to **Full checks** to see the warning block the release.
2. Compare the [clean receipt](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-clean) with the [tilted scan](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-skewed). Both reads of the tilted image match the printed **₹667.30**, yet DocShield requests review.
3. Filter for prevented errors or correct totals held back. In [CORD-071](https://sabarishr08.github.io/DocShield-AI/#case=CORD-071) the model returned Rp 22,000 twice. The label *Kembali* refers to change. The reference total was Rp 198,000.

The explorer replays saved readings. It requires no account, API key or GPU. Download [index.html](docs/index.html) and open it locally to use the charts and receipt explorer offline. CORD examples show parsed fields. Only synthetic receipt images are embedded.

The benchmark tab compares accepted accuracy with coverage. Use the dataset switch to see the 64 stress receipts and 95 CORD receipts separately. The original eight-case simulator in DocShield.html is independent of this measured replay.
