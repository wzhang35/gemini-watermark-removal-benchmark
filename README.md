# Gemini Visible Watermark Removal Benchmark

How well do four tools remove the visible Gemini sparkle while preserving the surrounding image? We tested the same 40 Nano Banana Pro images on November 19, 2026. Every input had a visible watermark in the bottom-right corner.

## Results

<!-- scores -->

**v1 · 2026-11-19 (SGT)**

| Method | Tested (SGT) | Score / 100 | Range across passes | No output / tested |
| --- | --- | ---: | ---: | ---: |
| GemClean | 2026-11-19 | 77.9 | 76.2–80.0 | 0/40 |
| geminiwatermark.io | 2026-11-19 | 36.5 | 33.8–39.4 | 0/40 |
| geminiwatermarkremover.io | 2026-11-19 | 32.7 | 30.0–35.0 | 0/40 |
| gradually.ai | 2026-11-19 | 16.2 | 16.2–16.2 | 12/40 |

[Run settings](runs/2026-11-19-v1/run.json) · [Per-image scores](runs/2026-11-19-v1/scores.csv) · [Responses and output hashes](runs/2026-11-19-v1/results.csv)

<!-- /scores -->

GemClean had the highest mean score on this set. **GemClean ran locally** on a CPU in FP32. The three other methods ran through their public websites. The GemClean team collected the outputs and maintains this benchmark.

The score measures visible residue and new damage in a native 384 × 384 corner crop. Higher is better. Each method's score averages three blind AI passes over all 40 images. The range shows the lowest and highest pass means. A confirmed “no watermark detected” response scores zero and stays in the denominator.

## Dataset v1

The 40 images come from Goku OpenLab's Nano Banana Pro collection. We screened 100 candidates in a fixed pseudorandom order to find 40 visible marks. This set measures removal on confirmed positives. It cannot estimate how often Gemini adds a mark or how often a tool edits an unmarked image.

[Dataset and selection](datasets/README.md) · [40 source links and fingerprints](datasets/v1.csv) · [Screening log](datasets/sampling.json)

## How to read the scores

The [November report](https://gemclean.app/blog/gemini-watermark-remover-benchmark) used human review. On December 12, 2026, we scored the **saved November outputs** with a fixed visual rubric. For example, GemClean's 77.9 is a mean out of 100. It does not represent a percentage of images approved by a reviewer.

The model first sees the output alone. A separate context checks the output against its input for a matching trace, broken details or a new patch. [Scoring rules and worked example](METHOD.md) · [Exact prompts](judge.json) · [Anonymous comparison panels](https://gemclean.app/benchmarks/gemini-visible-40/blind-crops.zip)

A [diagnostic repeat](METHOD.md#repeatability) kept the same ordering, although one paired judge missed seven of eight marked controls. Treat small score differences cautiously. The repeat has no effect on the main table.

## Recalculate locally

Run the following from the repository root with Python 3.9 or newer. No network, model access or image downloads are needed to verify the saved scores.

```sh
python3 -B score.py
python3 -B score.py --repeat 2026-12-12
```

[What can be reproduced](METHOD.md#reproduction) · [Recorded visual observations](judgments/2026-12-12)
