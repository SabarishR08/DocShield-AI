# DocShield AI

**BharatGen Patram Innovision · Track 3 · Zero silent errors**

A clerk reviewing small expense receipts needs the printed final total. DocShield asks Patram 1.5 for that number, independently prompts the same model to transcribe the summary, then decides whether to release the number, request a review or abstain. The system only extracts a field. It does not certify a receipt or authorise a payment.

## First run

1. Open **DocShield.html** in a browser to explore eight simulated decisions offline. Switch between single read, agreement and full checks on “Wrong arithmetic”. Try “Low resolution” to see a shared error get through. All the readings in that file are handwritten test fixtures.
2. For real inference, import **DocShield-Track3.ipynb** into Colab or Kaggle and enable a CUDA GPU and internet. The notebook embeds the source. You can also use the commands below in this directory.
3. Review the [Patram 1.5 access conditions](https://huggingface.co/bharatgenai/Patram1.5-7B) under your own Hugging Face account. BharatGen receives the account details listed there when you apply. Store a read token with access to this gated model as the secret HF_TOKEN. Keep the token out of your source, chat, notebook cells and recordings.
4. Start with the two development pages. Inspect the actual output before launching the full experiment. Save the result bundle before ending the GPU session.

Use Python 3.10–3.12 and an existing CUDA build of PyTorch with its matching torchvision. BharatGen documents torch 2.10.0 and Transformers 4.57.6. The notebook keeps the runtime's torch pair. The full BF16 path targets a GPU with at least 20 GB of memory and native BF16 support. On smaller cards, auto mode tries experimental 4-bit NF4 with bitsandbytes. It may fail with the custom model or alter accuracy. Use the same precision for all comparisons. Even NF4 first downloads the original weights, so allow at least 20 GB of free disk. Both paths load BharatGen's custom model code. Review it before running. The loader pins each run to the resolved model commit and records it. For repeat runs set PATRAM_REVISION and CORD_REVISION to the full saved commit IDs.

## Commands

With the project unzipped, run these locally to check the verifier without downloading any model.

~~~sh
python -m pip install pillow reportlab==4.4.10 pypdfium2==5.13.0
python -m unittest -v
python demo.py
python cases.py
~~~

For GPU evaluation in a clean environment with the CUDA torch pair, configure HF_TOKEN through a secret manager first.

~~~sh
python -m pip install -r requirements.txt
python evaluate.py --set dev
python evaluate.py --set all --precision auto
~~~

The last command is the complete evaluation entry point. It takes no ground truth as model input. It prints both sets of metrics, saves a row per case and creates a two-page write-up from the results. Use an empty output directory for an independent rerun. Interrupted runs with identical settings reuse cached model responses under the same output directory. Each cache key covers prompts, adapter source, image pixels and model configuration. To test a single permitted INR receipt, use the following command.

~~~sh
python evaluate.py --image synthetic/IN-01-clean.png
~~~

For a small diagnostic run use **--set stress --limit 8**. For a reproducibility check use **--set all --out fresh**. Partial runs do not generate a final report.

## What counts as a silent error?

A silent error is an accepted amount different from the reference, including an accepted amount when there is no unique printed answer. Every amount is parsed in hundredths of the local currency. Numeric comparisons are exact. The reference is available only to the scorer and the post-run viewer. Handwritten responses in demo.py never enter evaluate.py.

| Method | Rule |
| --- | --- |
| Single read | Release a single parseable amount. Otherwise abstain. |
| Agreement | Require the same amount from the direct and structured prompts. |
| Full checks | Also require valid structured evidence, a recognised final-total label, no warning and matching arithmetic. |

The full policy reconciles subtotal + tax + fees − discount. A missing optional adjustment contributes zero. A missing subtotal blocks release. If both reads find no amount, the verifier abstains when the schema is valid and no conflicting totals or instruction warnings need a person. Disagreement or a failed check goes to review. No amount is returned on either withheld route. A summary that fails the JSON schema triggers one extra Patram call with a separate prompt. Disagreements and valid warnings never trigger this retry. The original and replacement are recorded in audit_retry, with counts and prompt in run.json. The baseline always uses the unchanged first read. Two reads from one model are correlated. They can both confidently copy the same wrong number.

## Test protocol

- **Development** uses two separate synthetic receipts with a different subtotal. Check prompts here. Freeze prompts and rules before scoring.
- **India stress set** includes eight base receipts rendered in several fonts and layouts, each with clean, arithmetic mismatch, missing, instruction, conflicting totals, faded, skewed and low-resolution variants. The 64 pages are paired observations. A wrong printed total is still the reference for transcription. Arithmetic inconsistency is a separate reason for review. A missing amount or competing totals has a null reference. Cash amounts and shop details are fictional.
- **Public benchmark** uses the [CORD v2 test split](https://huggingface.co/datasets/naver-clova-ix/cord-v2), 100 Indonesian receipts. The public task is a field-level evaluation of total.total_price. Rows without one unambiguous parseable reference are listed before scoring. Counts and reasons appear in cord_excluded.json. CORD checks transfer across layouts and languages. It cannot establish performance on Indian businesses. This is a custom metric, so avoid comparing it with published full-document CORD scores.
- **Data discipline** keeps the two sources separate and never tunes on the test split. Use synthetic, public or expressly permitted pages. Never use real Aadhaar, PAN, medical or bank records. Verify rights before sharing results. The benchmark images and model weights are downloaded to the runtime only.

| Metric | Calculation |
| --- | --- |
| Accepted accuracy | Correct accepts divided by all accepts. Undefined at zero coverage. |
| Coverage | Accepted cases divided by scored cases. |
| Review / abstain rates | Cases on each route divided by scored cases. |
| Wrong accepted | Absolute count of silent errors. |
| Correct release rate | Correct accepts divided by scored cases. |

Report accuracy alongside coverage and review rate to expose the cost of rejecting hard cases. A strict method could defer most pages with uncommon layouts. Inspect errors and withheld good cases. A low wrong count alone does not prove a useful system.

## Output and handoff

| File under runs/all | Use |
| --- | --- |
| review.html | Offline interactive viewer using actual stress-set responses from this run |
| summary.json, metrics.csv | Paired method comparison per dataset |
| stress.jsonl, cord.jsonl | Raw answers, reference, decisions and reasons for each evaluated receipt |
| per_condition.json | Results for each of the eight stress conditions |
| cord_excluded.json | Unscorable public rows and exclusion reasons |
| run.json | Prompt text, revisions, hardware, precision, code fingerprints and runtime versions |
| DocShield-report.pdf | Two-page technical draft generated after a complete run |

Before submitting, inspect the actual evidence. Check whether arithmetic and printed-instruction cases reached review. Manually examine a failure. If anything is wrong, document and fix it, then rerun with a fresh folder. Confirm the public repository runs from a clean environment. Publish source, README, the synthetic generator and reviewed evaluation evidence. Exclude secrets, gated model files, inference caches and unreviewed raw outputs. Record a demo of up to three minutes using the real review.html. Submit through [HackerEarth](https://www.hackerearth.com/community/challenges/hackathon/bharatgen-hackathon-2026/). No registration, publication or submission happens from this code.

## Attribution

- [BharatGen, Patram 1.5](https://huggingface.co/bharatgenai/Patram1.5-7B), Apache 2.0. Patram alone performs document reading.
- [Park et al., CORD](https://github.com/clovaai/cord), Document Intelligence Workshop at NeurIPS 2019. Dataset by NAVER CLOVA under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes in this evaluation are field selection and numeric normalization.
- [Track details and judging guidance](https://bharatgen.hackerearth.com/).


## Team — Neural Nomads

- Sabarish R
- Shafeeq S
- Sengan S
- Sanjai R

**Hackathon:** Patram Innovision Hackathon by BharatGen — Track 3: Zero Silent Errors  
**Institution:** Panimalar Engineering College, Chennai (CSBS)

## Evaluation Status

This repository includes the patched structured-retry revision (`evaluate.py`, `report.py`, `README.md`). Final GPU evaluation results on the 64 synthetic stress receipts and CORD v2 test split are **pending** until the running Colab session completes and `DocShield-results.zip` is reviewed. No measured benchmark scores are claimed here.
