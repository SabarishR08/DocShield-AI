# DocShield AI submission fields

## Title

DocShield AI — Verifying receipt totals with Patram 1.5

## Theme

Track 3: Zero silent errors (Hugging Face model)

## Description

Neural Nomads built DocShield AI to help expense reviewers decide when they can use a receipt total automatically. Patram 1.5-7B reads the same receipt with two prompts. One asks for the final amount. The other extracts the printed label, amounts and warning flags. DocShield verifies their agreement, checks the label and reconciles the arithmetic. It releases a total only when the checks pass. Otherwise, it routes the receipt to a reviewer or abstains.

On 64 synthetic Indian stress receipts and 95 annotated CORD v2 test receipts, DocShield blocked all 11 observed single-read errors. It automatically accepted 93 correct answers out of 159 receipts, for 58.5% coverage and 100% accuracy among accepted answers. It released no amounts on the 16 receipts with missing or conflicting totals.

This protection had a cost. DocShield withheld 46 correct first readings. On one tilted scan, both readings matched the printed ₹667.30 but the audit mixed up tax, fees and discount. Its ₹707.30 calculation triggered unnecessary review. The interactive explorer shows this case, all three policies and every saved decision. Zero observed errors on this sample does not guarantee future performance.

## Instructions to run

Open the demo link, select Receipt explorer and compare Agreement with Full checks. The saved evaluation runs in a browser without a GPU or token. For offline use, extract the source archive and open docs/index.html. From the repository root, run the following commands to verify the measured results.

```sh
python -m pip install pillow reportlab==4.4.10 pypdfium2==5.13.0
python -m unittest -v
```

The README gives the separate procedure for fresh GPU inference.

## Links and uploads

| Field | Value |
|---|---|
| Demo | https://sabarishr08.github.io/DocShield-AI/ |
| Video | https://sabarishr08.github.io/DocShield-AI/watch.html |
| Repository | https://github.com/SabarishR08/DocShield-AI |
| Presentation | DocShield-Presentation.pptx |
| Source code | DocShield-Source.zip |
| Additional file | DocShield-report.pdf |
| Snapshots | benchmarks.png and tilted.png |

If the video field requires a specific video host, use the supplied DocShield-Demo.mp4 for that upload.
