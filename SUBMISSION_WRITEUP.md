# DocShield AI
## Can an expense clerk trust a receipt total?

Neural Nomads · BharatGen Patram Innovision Hackathon · Track 3

A clerk can correct a flagged amount before an expense reaches the ledger. A wrong amount that looks plausible may travel through an entire approval process. DocShield tackles one narrowly defined task. It decides whether to release the printed final purchase total before payment or change.

## What the model sees

Patram 1.5-7B reads the image twice. The first prompt asks for the final total. The second asks for the exact label, subtotal, discount, tax, fees, a warning and the total. Both prompts use the same model and can repeat the same error. A malformed structured response gets one format retry. Valid warnings and disagreements are left intact.

The verifier compares values in integer hundredths of the local currency. It requires agreement, valid fields, a final-total label, no warning and a matching subtotal plus tax and fees minus discounts. Review and abstention both suppress the amount. A reviewer sees the proposed readings and reason. A cleanly missing total can produce an abstention. The reference total is reserved for scoring.

## How we measured the trade-off

We compared three policies on identical model readings. A single read accepts any usable first amount. Agreement requires matching readings. Full checks also require the supporting evidence to pass. A wrong release includes any amount on a receipt without a unique total.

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

## What changed for a reviewer

The single-read policy released 150 amounts, including 11 errors. Agreement still released nine errors. Full checks accepted 93 correct totals, sent 61 receipts to review and abstained on five. They withheld 46 correct baseline totals as well as all 11 baseline mistakes. An office using this policy would still need capacity to inspect many receipts.

**Conflicting totals.** On IN-01-conflict both prompts returned ₹807.30. The document had two competing totals. Agreement would have released the amount. The warning sent the case to review.

**Unnecessary review.** The printed values give ₹656.00 + ₹31.30 tax + ₹10.00 fee − ₹30.00 discount = **₹667.30**. The audit assigned three values to the wrong fields. It calculated ₹656.00 + ₹30.00 + ₹31.30 − ₹10.00 = **₹707.30**. The ₹40 difference triggered review, even though the proposed total was correct. This was IN-01-skewed. The clean version passed.

**Missing evidence.** On CORD-081 the first reading matched the annotated total. The audit did not supply a usable subtotal, so the verifier could not reconcile the amount.

## Limits and next experiment

These results apply to 159 scored receipts on a single saved run. Eight synthetic layouts cannot capture every printing convention. CORD contributes public examples, but no unanswerable receipts in the scored subset. The system checks extraction and arithmetic. It cannot prove a document is genuine or authorize payment.

Next, compare a higher-resolution crop of disputed fields with the original audit. Measure additional correct releases and every new wrong release. Evaluate missing-subtotal handling, multilingual labels and tax or discount assignments separately. Keep the original three policies as fixed comparisons and test changes on new receipts before making broader claims.

[Interactive evidence](https://sabarishr08.github.io/DocShield-AI/) · [Code and reproduction instructions](https://github.com/SabarishR08/DocShield-AI)
