# DocShield AI

**Which receipt totals can an expense clerk enter without a second look?** DocShield uses two prompts on BharatGen Patram 1.5 and checks the answers against the receipt's printed arithmetic. It releases a total, requests review or leaves the amount blank.

[Explore the 159 receipts](https://sabarishr08.github.io/DocShield-AI/) · [Watch the walkthrough](https://sabarishr08.github.io/DocShield-AI/watch.html) · [Presentation](docs/DocShield-Presentation.pptx) · [Two-page report](docs/DocShield-report.pdf) · [Metrics CSV](docs/metrics.csv)

On this evaluation, DocShield blocked **all 11 wrong releases** observed with a single read. It accepted **93 of 159 receipts (58.5%)**. All 93 matched their references. It sent 61 to review and abstained on five. Across the 16 receipts with missing or conflicting totals it released **zero amounts**.

The cost was **46 correct first readings withheld**, including 18 on the stress set and 28 on CORD. These results describe the saved run. They do not guarantee error-free operation on new documents.

[![Accepted accuracy versus coverage and outcomes for all three policies](docs/benchmarks.png)](https://sabarishr08.github.io/DocShield-AI/)

## Try the receipt explorer

1. Open [two conflicting totals](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-conflict&policy=agreement). Both readings return ₹807.30. Switch to **Full checks** to see the warning block the release.
2. Compare the [clean receipt](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-clean) with the [tilted scan](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-skewed). Both reads of the tilted image match the printed **₹667.30**, yet DocShield requests review.
3. Filter for prevented errors or correct totals held back. In [CORD-071](https://sabarishr08.github.io/DocShield-AI/#case=CORD-071) the model returned Rp 22,000 twice. The label *Kembali* refers to change. The reference total was Rp 198,000.

The explorer replays saved readings. It requires no account, API key or GPU. Download [index.html](docs/index.html) and open it locally to use the charts and receipt explorer offline. CORD examples show parsed fields. Only synthetic receipt images are embedded.

### Why the tilted scan failed

The printed values give ₹656.00 + ₹31.30 tax + ₹10.00 fee − ₹30.00 discount = **₹667.30**. The audit assigned three values to the wrong fields. It calculated ₹656.00 + ₹30.00 + ₹31.30 − ₹10.00 = **₹707.30**. The ₹40 difference triggered review, even though the proposed total was correct.

[![IN-01-skewed with its receipt, readings and failed arithmetic check](docs/tilted.png)](https://sabarishr08.github.io/DocShield-AI/#case=IN-01-skewed)

## Measured results

| Dataset | Policy | Accepted | Wrong | Review | Abstain | Accepted accuracy | Coverage |
|---|---|---:|---:|---:|---:|---:|---:|
| Stress | Single read | 55/64 | 7 | 0 | 9 | 87.3% | 85.9% |
| Stress | Agreement | 54/64 | 6 | 5 | 5 | 88.9% | 84.4% |
| Stress | **Full checks** | **30/64** | **0** | 29 | 5 | **100%** | **46.9%** |
| CORD v2 | Single read | 95/95 | 4 | 0 | 0 | 95.8% | 100% |
| CORD v2 | Agreement | 93/95 | 3 | 2 | 0 | 96.8% | 97.9% |
| CORD v2 | **Full checks** | **63/95** | **0** | 32 | 0 | **100%** | **66.3%** |

**Accepted accuracy** divides correct releases by all releases. **Coverage** divides releases by all scored receipts. A silent error is a wrong amount or any release when no unique reference exists. Single read, agreement and full checks released amounts on 7, 6 and 0 of the 16 unanswerable stress receipts, respectively. CORD had no such cases.

The stress set pairs eight synthetic Indian layouts with eight conditions per layout. The [CORD v2 test split](https://huggingface.co/datasets/naver-clova-ix/cord-v2) contains 100 Indonesian receipts. Five [excluded rows](docs/cord_excluded.json) lacked a total_price annotation. All policies use the same saved readings.

[Decisions and evidence](docs/decisions.json) · [Summary](docs/summary.json) · [Stress by condition](docs/per_condition.json) · [Run metadata and source hashes](docs/run.json)

## How the verifier works

```mermaid
flowchart TD
    R[Receipt pixels] --> A[Patram direct total]
    R --> B[Patram structured audit]
    B --> C{Valid schema?}
    C -->|No| D[One format retry]
    C -->|Yes| V[Check agreement, label, warning and arithmetic]
    D --> V
    A --> V
    V -->|Checks pass| E[Accept amount]
    V -->|Unresolved evidence| F[Review without amount]
    V -->|Both missing without conflict| G[Abstain]
```

The prompts use **one model**, so their mistakes can be correlated. The audit requests label, subtotal, discount, tax, fees, warning and total. A malformed audit may trigger one retry. Disagreement or a valid warning alone never triggers it. There were 16 retries on stress and eight on CORD. Verification uses integer hundredths of the local currency. Reference labels enter only during scoring.

## Check the results locally

Use Python 3.12 in the repository root. The tests replay all three policies, compare the six rows of metrics, check the source and synthetic image hashes, and verify that the offline dashboard matches the evidence.

```sh
python -m pip install pillow reportlab==4.4.10 pypdfium2==5.13.0
python -m unittest -v
```

To rebuild the explorer after a display change, run `python build_dashboard.py`. The [original simulator](DocShield.html) uses eight illustrative cases. The measured results above come from the saved evaluation.

## Run fresh inference

Use a compatible CUDA GPU and supply Hugging Face access through a local secret named `HF_TOKEN`. The saved run used a Tesla T4 and NF4 weights. In a separate Linux environment with PyTorch and CUDA installed, run the following from the repository root.

```sh
python -m pip install -r requirements.txt
export PATRAM_REVISION=02bef1fe7f87ee19288aacca852a7314567e3d96
export CORD_REVISION=7f0115a4b758a71d6473b8d085751692da2fef98
python evaluate.py --set all --precision nf4 --out fresh
```

See [run.json](docs/run.json) for exact versions. Hardware and runtime changes may affect fresh model output. Keep new results separate from the published evidence.

## What would improve coverage?

Reread disputed fields at higher resolution, distinguish missing subtotals from zero values, expand multilingual label recognition and check tax and discount assignments against their printed positions. Each change needs a fresh comparison against all three policies. The proposed coverage ranges of 60–70% on stress and 75–85% on CORD are goals only.

## Credits

**Neural Nomads** · Sabarish R, Sanjai R, Sengan S and Shafeeq S

BharatGen Patram Innovision Hackathon 2026 · Track 3 · Zero silent errors

Model from [BharatGen](https://huggingface.co/bharatgenai/Patram1.5-7B). [CORD v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) by NAVER CLOVA, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected and normalized annotated totals for scoring. The published replay omits CORD images and raw model responses.
