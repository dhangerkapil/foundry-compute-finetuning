# Round 2: two-pack measurement

This scorecard covers Track A extraction (`a-extract`) and Track B coding (`b-code`) under O20. The other two pattern packs, `a-code` and `b-extract`, are outside this scoped measurement. It does not complete the original four-pack experiment.

## Learn

### What this measures

Extraction turns financial documents into fields that can be checked. Coding proposes a label from a closed taxonomy. Both feed a human review workflow; these scores do not authorize a financial decision ([workshop use cases](../../docs/PLAN.md#3-the-six-use-cases-and-their-labs)). The extraction primary metric is field F1, the balance of correct fields and missing or wrong fields. The coding primary metric is top-1 accuracy, the share of correct first labels ([scoring implementation](../../labs/round2/evaluate.py)).

Invalid or empty outputs always count as wrong for exact match and business metrics. Field F1 uses the unchanged pre-registered scorer: invalid and empty answers stay in the denominator, and correctly parsed fields from schema-invalid objects can still earn field credit ([original extraction scorer](../../labs/lab01/evaluate.py)). [Lead clarification Q66](o20-metric-clarification.json) requires the unchanged primary scorer and a secondary strict field-F1 sensitivity after the freeze, never used for selection.

```mermaid
flowchart LR
  V["Frozen validation: 200 items"] --> S["Choose epoch and request settings"]
  S --> F["Freeze models, prompts and held-out sets"]
  F --> P["Untuned and round-2 first answers"]
  P --> C["Paired 95% intervals and full error counts"]
```

The [selection receipt](o20-selection.json) uses validation only. The [original measurement plans](#source-components) freeze the same prompt and request settings for the current untuned and tuned model within each pack. Each item has one first answer, with no answer retry or reasoning-text substitution. The [measured reports](#source-components) pair the same item identities and retain request failures.

An observed favorable difference requires a positive paired difference whose 95% interval excludes zero. An interval including zero means **no significant difference**. A missing measurement is **unmeasured**, which says nothing about statistical significance. These are document bootstrap intervals with 2,000 draws; template correlation and small realistic samples limit their interpretation ([paired statistics](../../harness/fsi_ft/stats.py), [evidence standard](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)).

The untuned model runs on Managed Compute and the tuned model runs serverless. Weight identity, runtime and quantization equivalence are **UNVERIFIED**. The observed difference does not isolate the effect of fine-tuning ([serving provenance](../CHECKS.md)).

### Selected recipes and their qualification

| Pack | Selected validation configuration | Epochs | Learning-rate multiplier | Reasoning effort | Completion cap | Validation gate |
|---|---|---:|---:|---|---:|---|
| a-extract | `a-extract-e1-lr03-medium-8192` | 1 | 0.3 | medium | 8192 | exploratory: failed pre-registered validation invalid-output gate (3/200) |
| b-code | `b-code-e1-lr03-high-8192` | 1 | 0.3 | high | 8192 | passed |

The preregistered validity gate requires fewer than 1% invalid first attempts: zero or one out of 200. An exploratory measurement does not repair or waive a failed gate. Epoch and request ranking uses the primary metric and paired validation intervals, then favors fewer epochs ([selection implementation](../../labs/round2/scoped_select.py)).

### Round 1 and round 2 beside each other

Round-1 values below are copied exactly from the original scorecards. They are not rewritten or rescored. The historical contracts recorded a 4,096-token completion cap and omitted explicit `reasoning_effort`. The separate round-1 validation diagnostic used medium effort; it is not the historical held-out run. The new comparison uses the selected effort above and an 8,192-token cap. Direct paired round-2 minus round-1 statistics were not computed here. Cross-round columns are descriptive, not evidence that round 2 beat round 1. There is no round-1 sealed-v2 result in these original packs. The invalid and empty percentages beside current scores describe current captures, not the copied round-1 scores.

#### a-extract: field_f1

Historical evidence: [round-1 scorecard](../lab01/trackA/scorecard.md) and [manifest](../lab01/trackA/manifest.json). Synthetic and realistic results stay together.

| Set | n | Round-1 base | Round-1 tuned | Current base | Round-2 tuned | Round 2 minus current base, paired 95% interval | Assessment |
|---|---:|---:|---:|---:|---:|---|---|
| Synthetic test | 300 | 0.9459 | 0.9597 | unmeasured | unmeasured | unmeasured | unmeasured |
| Realistic | 20 | 0.9223 | 0.9628 | 0.9169<br/>invalid 0.00%, empty 0.00% | 0.9626<br/>invalid 0.00%, empty 0.00% | +0.0457 [+0.0026, +0.0950] | observed favorable difference; tuning effect not isolated |
| Sealed v2 | 100 | unmeasured | unmeasured | 0.9389<br/>invalid 0.00%, empty 0.00% | 0.9479<br/>invalid 4.00%, empty 0.00% | +0.0090 [-0.0145, +0.0294] | no significant difference |

#### b-code: accuracy

Historical evidence: [round-1 scorecard](../lab02/trackB/scorecard.md) and [manifest](../lab02/trackB/manifest.json). Synthetic and realistic results stay together.

| Set | n | Round-1 base | Round-1 tuned | Current base | Round-2 tuned | Round 2 minus current base, paired 95% interval | Assessment |
|---|---:|---:|---:|---:|---:|---|---|
| Synthetic test | 300 | 0.7233 | 0.8600 | unmeasured | unmeasured | unmeasured | unmeasured |
| Realistic | 20 | 0.9000 | 0.7500 | 0.9000<br/>invalid 0.00%, empty 0.00% | 0.8500<br/>invalid 0.00%, empty 0.00% | -0.0500 [-0.1500, +0.0000] | no significant difference |
| Sealed v2 | 100 | unmeasured | unmeasured | 0.8300<br/>invalid 0.00%, empty 0.00% | 0.9200<br/>invalid 1.00%, empty 0.00% | +0.0900 [+0.0200, +0.1700] | observed favorable difference; tuning effect not isolated |

The 20-item realistic sets are agent-written, not human gold. The sealed-v2 set is a separate 100-item assessment. Missing results are not zero scores. The original four-pack, five-model comparison and two-sample confidence experiment remain outside this scoped scorecard ([original plan](../../docs/T78-EVALUATION-PLAN.md)).

### Secondary sensitivity: strict extraction field F1

This is computed after the capture freeze and is **never used for selection**. A schema-invalid record earns zero field credit: TP becomes zero, every known gold field is a false negative, and every original asserted field is a false positive. UNKNOWN and null retain the primary scorer's abstention convention. Valid records keep their original counts. Both models use the same rule and the same paired items, with 2,000 deterministic bootstrap draws and a 95% interval ([saved-answer sensitivity](o20-a-strict-sensitivity.json), [implementation](../../labs/round2/scoped_sensitivity.py)).

| Set | n | Current base strict F1 | Round-2 strict F1 | Round 2 minus base, paired 95% interval | Assessment | Agreement with primary |
|---|---:|---:|---:|---|---|---|
| Synthetic test | 300 | unmeasured | unmeasured | unmeasured | unmeasured | unmeasured |
| Realistic | 20 | 0.9169<br/>invalid 0.00%, empty 0.00% | 0.9626<br/>invalid 0.00%, empty 0.00% | +0.0457 [+0.0026, +0.0950] | observed favorable difference; tuning effect not isolated | same sign and significance |
| Sealed v2 | 100 | 0.9389<br/>invalid 0.00%, empty 0.00% | 0.9479<br/>invalid 4.00%, empty 0.00% | +0.0090 [-0.0145, +0.0294] | no significant difference | same sign and significance |

Invalid and empty counts below apply identically to the primary and strict sensitivity; no answer is dropped or regenerated.

### Every validation configuration

An empty answer is blank final content from a response without a request error. Invalid output also includes schema failures and request errors. Therefore zero empty answers can coexist with a failed validity gate. All 200 first attempts remain in the denominator ([score_samples and summarize](../../labs/round2/evaluate.py)).

| Pack | Epochs | Effort | Status | n | Primary metric | Empty | Invalid | Request errors | Chosen |
|---|---:|---|---|---:|---:|---:|---:|---:|---|
| a-extract | 1 | medium | complete | 200 | 0.9822 | 0 | 3 | 1 | yes |
| a-extract | 1 | high | complete | 200 | 0.9684 | 0 | 11 | 5 | no |
| a-extract | 2 | medium | complete | 200 | 0.9731 | 0 | 7 | 6 | no |
| a-extract | 2 | high | complete | 200 | 0.9747 | 0 | 11 | 5 | no |
| a-extract | 3 | medium | complete | 200 | 0.9645 | 1 | 10 | 9 | no |
| a-extract | 3 | high | complete | 200 | 0.9579 | 0 | 12 | 5 | no |
| b-code | 1 | medium | complete | 200 | 0.9200 | 2 | 3 | 0 | no |
| b-code | 1 | high | complete | 200 | 0.9250 | 0 | 0 | 0 | yes |
| b-code | 2 | medium | complete | 200 | 0.9200 | 7 | 7 | 0 | no |
| b-code | 2 | high | complete | 200 | 0.9100 | 3 | 3 | 0 | no |
| b-code | 3 | medium | complete | 200 | 0.8500 | 18 | 20 | 1 | no |
| b-code | 3 | high | complete | 200 | 0.9250 | 4 | 5 | 1 | no |

Declared deviation: **fallback not run under lead instruction O20; carried into round 3 (T83)** ([lead instruction Q64](o20-approval.json)). No other tuning is justified by these held-out results. A failed-gate extraction result is not an empty-answer defect fixed claim.

### Held-out output reliability

| Pack | Set | Model | n | Empty / n | Invalid / n | Request errors / n |
|---|---|---|---:|---:|---:|---:|
| a-extract | Synthetic test | base | 300 | unmeasured | unmeasured | unmeasured |
| a-extract | Synthetic test | round2 | 300 | unmeasured | unmeasured | unmeasured |
| a-extract | Realistic | base | 20 | 0/20 (0.00%) | 0/20 (0.00%) | 0/20 (0.00%) |
| a-extract | Realistic | round2 | 20 | 0/20 (0.00%) | 0/20 (0.00%) | 0/20 (0.00%) |
| a-extract | Sealed v2 | base | 100 | 0/100 (0.00%) | 0/100 (0.00%) | 0/100 (0.00%) |
| a-extract | Sealed v2 | round2 | 100 | 0/100 (0.00%) | 4/100 (4.00%) | 0/100 (0.00%) |
| b-code | Synthetic test | base | 300 | unmeasured | unmeasured | unmeasured |
| b-code | Synthetic test | round2 | 300 | unmeasured | unmeasured | unmeasured |
| b-code | Realistic | base | 20 | 0/20 (0.00%) | 0/20 (0.00%) | 0/20 (0.00%) |
| b-code | Realistic | round2 | 20 | 0/20 (0.00%) | 0/20 (0.00%) | 0/20 (0.00%) |
| b-code | Sealed v2 | base | 100 | 0/100 (0.00%) | 0/100 (0.00%) | 0/100 (0.00%) |
| b-code | Sealed v2 | round2 | 100 | 0/100 (0.00%) | 1/100 (1.00%) | 1/100 (1.00%) |

### Design choices, time and cost

The scoped comparison reuses the two trained pilot winners and measures the untuned base again under the same selected requests. Reusing historical base calls would mix request settings. Selecting on a sealed score, dropping failed requests, and retrying empty answers would change the experiment; none is part of this plan. One sample per item keeps this measurement separate from the planned agreement signal. **Auto-accept at 99% precision is not measured here**, so no auto-accept or review-time saving is claimed ([frozen scope](#source-components)).

Rendering this page makes no model calls. Capture timing depends on the recorded serving windows and throughput. Paid-operation estimates belong in [SPEND](../SPEND.md), and resource owners, deletion deadlines and cleanup receipts belong in [RESOURCES](../RESOURCES.md). No unavailable usage or hosting cost is treated as zero ([Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)).

## Do

### 1. Rebuild the measured comparison

**Do this:** From the repository root, run [scoped_eval.report](../../labs/round2/scoped_eval.py) against each original frozen plan. It reads saved answers and does not send model requests.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_eval report --plan "evidence/round2/scoped/t78-o20-20261213-b/plan.json" --output "evidence/round2/scoped/t78-o20-20261213-b/report.json"
.venv\Scripts\python.exe -m labs.round2.scoped_eval report --plan "evidence/round2/scoped/t78-o20-20261213-a/plan.json" --output "evidence/round2/scoped/t78-o20-20261213-a/report.json"
.venv\Scripts\python.exe -m labs.round2.scoped_sensitivity --plan "evidence/round2/scoped/t78-o20-20261213-a/plan.json" --output "evidence/round2/o20-a-strict-sensitivity.json" --clarification "evidence/round2/o20-metric-clarification.json"
```

**You should see:** The existing immutable report, or a report containing measured and explicitly unmeasured cells.

**What just happened:** The reporter checked saved response bindings and recomputed complete paired comparisons.

**If it goes wrong:** Keep the original receipts. A changed hash or incomplete capture needs reconciliation; do not retry answered items.

### 2. Render this scorecard

**Do this:** Run [scoped_report.write](../../labs/round2/scoped_report.py) with the exact receipts.

```powershell
.venv\Scripts\python.exe -m labs.round2.scoped_report --bundle "evidence/round2/o20-report-bundle.json" --output "evidence/round2/scorecard.md"
```

**You should see:** This Markdown scorecard, including all twelve validation configurations and both historical packs.

**What just happened:** The renderer copied the historical headline values and added the current measured evidence without rescoring round 1.

**If it goes wrong:** Check the named report, plan and selection hashes. Missing measurements must remain unmeasured.

### 3. Read the decision and verify cleanup

**Do this:** Read the synthetic, realistic and sealed rows together. Then inspect the recorded cleanup using [the resource ledger](../RESOURCES.md), written by the owning lifecycle code.

```powershell
Get-Content -LiteralPath "evidence/round2/scorecard.md"
Get-Content -LiteralPath "evidence/RESOURCES.md"
```

**You should see:** Every claimed favorable result has a paired interval above zero. Failed validation gates stay failed, and deleted measurement deployments have receipts.

**What just happened:** You separated quality, uncertainty, service reliability and resource cleanup before deciding what needs further work.

**If it goes wrong:** An unresolved cleanup or missing set remains outstanding. Keep it visible in the task and evidence rather than marking the experiment complete.

## Source components

This is a presentation merge only. Each component retains its original frozen plan, model selection and measured report. No composite capture freeze was created. The bundle does not authorize requests or change a model choice. The [reporting-only manifest](o20-report-bundle.manifest.json) binds the presentation inputs.

| Packs | Sets | Original plan | Frozen plan SHA-256 | Measured report | Original selection |
|---|---|---|---|---|---|
| b-code | sealed-v2, realistic, test | [t78-o20-20261213-b](scoped/t78-o20-20261213-b/plan.json) | `a1bf8d1843c95c80e80967c09e6bb8dc93594e162fdcb8f7ba4d8c42a3b358f6` | [report](scoped/t78-o20-20261213-b/report.json) | [selection](o20-b-code-selection.json) |
| a-extract | sealed-v2, realistic, test | [t78-o20-20261213-a](scoped/t78-o20-20261213-a/plan.json) | `3182106a78bede111ed2a8a8d976218f236a40541584d399e0245b2519f0ee42` | [report](scoped/t78-o20-20261213-a/report.json) | [selection](o20-a-extract-selection.json) |

## Input receipts

| Input | SHA-256 |
|---|---|
| [evidence/round2/o20-report-bundle.json](o20-report-bundle.json) | `97f50b576a2f47c35f1efc60252fc719bd0995febeb8e2de600f2c34e5545368` |
| [evidence/round2/o20-selection.json](o20-selection.json) | `1fcd04fb459db2924c5180962c12bf4633fce0354fcddbf02359e6fdfe85d537` |
| [evidence/round2/scoped/t78-o20-20261213-b/plan.json](scoped/t78-o20-20261213-b/plan.json) | `2222f89d99a3e9dd871af6d11b2344b23876be2a5682edbcd890daa457a38135` |
| [evidence/round2/scoped/t78-o20-20261213-b/report.json](scoped/t78-o20-20261213-b/report.json) | `de3eeb2b93db3cc0a4d70ca9939cd359c7f13b23234a5395d1ba2dad1e9ec08f` |
| [evidence/round2/o20-b-code-selection.json](o20-b-code-selection.json) | `7ee0c50c6f7a9008d769a3da986804a97491c9abd53743357c719729a1d13e72` |
| [evidence/round2/scoped/t78-o20-20261213-a/plan.json](scoped/t78-o20-20261213-a/plan.json) | `48bad9447263dd808996e73ddf20c741e9d52ff3582df505f38c28359cb059e8` |
| [evidence/round2/scoped/t78-o20-20261213-a/report.json](scoped/t78-o20-20261213-a/report.json) | `8caefb7cec05b4d3ad3257d568191602e41a69fb1d441f26b7d77dff4024172f` |
| [evidence/round2/o20-a-extract-selection.json](o20-a-extract-selection.json) | `7ecf5793fdc79e3f77890125073b08093be7875fe918c1a52ab13a282259ee90` |
| [evidence/round2/o20-approval.json](o20-approval.json) | `d62f4e551b75f5b867ac5f789929b90560fd9fb403e5c83848d6012f7bfaf131` |
| [evidence/round2/o20-metric-clarification.json](o20-metric-clarification.json) | `0e36842e43778caa71d8ca7ee3e6d8e1f14ab5bc27249055fad4da8d7f0e59e2` |
| [evidence/round2/o20-a-strict-sensitivity.json](o20-a-strict-sensitivity.json) | `695755b14abff74afc8d7a241ece5771282581c64bfce780fd93ccff8276d147` |
| [evidence/lab01/trackA/scorecard.md](../lab01/trackA/scorecard.md) | `7173483ab7bedb3ddfb951470d24f8178fe2079a5c5dddea4585409a3d6da501` |
| [evidence/lab01/trackA/manifest.json](../lab01/trackA/manifest.json) | `41f61e04599e7c110a7c7545aeeeed9b24e405df96cba6e03678ee5129c1376f` |
| [evidence/lab02/trackB/scorecard.md](../lab02/trackB/scorecard.md) | `8b1bf5033dab5566e9a5696069e36c930ef77f892d290f01e8e83465102de740` |
| [evidence/lab02/trackB/manifest.json](../lab02/trackB/manifest.json) | `1e7d200c6aa9dd3ee3987cb7d685aef694414310b13c77743076646abb36fa57` |

## Sources

- [Current paired measurements](#source-components)
- [Frozen O20 measurement plan](#source-components)
- [Validation-only model selection](o20-selection.json)
- [Round-1 extraction evidence](../lab01/trackA/scorecard.md)
- [Round-1 coding evidence](../lab02/trackB/scorecard.md)
- [Selection implementation](../../labs/round2/scoped_select.py)
- [Capture and paired-report implementation](../../labs/round2/scoped_eval.py)
- [Scoring definitions](../../labs/round2/evaluate.py)
- [Secondary strict field-F1 implementation](../../labs/round2/scoped_sensitivity.py)
- [Paired bootstrap implementation](../../harness/fsi_ft/stats.py)
- [Workshop evidence standard](../../docs/PLAN.md#7-beforeafter-evidence-standard-mandatory-for-every-fine-tuning-lab)
- [Microsoft Foundry cost management](https://learn.microsoft.com/azure/foundry/fine-tuning/cost-management)
