# Gemini Visible Watermark Removal Benchmark

How well can a tool remove the Gemini sparkle without damaging nearby details? The GemClean team compares tools on the same images using blind AI review under the [Evaluation Protocol (2026-12-12)](METHOD.md).

[Dataset v1.1 (2026-12-15)](datasets/README.md) is available with 50 images. The results below use **Dataset v1 (2026-11-19)**.

## Results

<!-- scores -->

| Method | Score / 100 ↑ | Zero-score images ↓ | No detection ↓ |
| --- | ---: | ---: | ---: |
| GemClean | 77.9 | 3 | 0 |
| geminiwatermark.io | 36.5 | 14 | 0 |
| geminiwatermarkremover.io | 32.7 | 15 | 0 |
| gradually.ai | 16.2 | 28 | 12 |

[Dataset v1](datasets/v1.csv) · [Run details](runs/2026-11-19-v1/run.json) · [Per-image scores](runs/2026-11-19-v1/scores.csv) · [Tool responses](runs/2026-11-19-v1/results.csv)

<!-- /scores -->

Higher scores mean less visible residue and less damage. **No detection** counts cases where the tool reported no watermark. Every input has one, so these cases are included in **zero-score images**.

## How scoring works

The judge inspects the bottom-right 384 × 384 pixels. A visible sparkle earns 0 points, a trace found only by comparing with the input earns 50, and no visible trace earns 100. New damage to structure or surface texture costs half the base score per category. We average three blind passes per image, then all image scores.

[Evaluation Protocol (2026-12-12)](METHOD.md) · [Judge prompts](judge.json) · [Recorded observations](judgments/2026-12-12)

## Examples

Open a crop to inspect it at full size. The numbers below the outputs are three-pass means.

| Method | p016 · Upholstery | p070 · Flatbread | p041 · Staircase |
| --- | :---: | :---: | :---: |
| Input | ![p016 Input – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-input.webp) | ![p070 Input – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-input.webp) | ![p041 Input – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-input.webp) |
| GemClean | ![p016 GemClean – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-gemclean.webp)<br>100 | ![p070 GemClean – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-gemclean.webp)<br>16.7 | ![p041 GemClean – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-gemclean.webp)<br>0 |
| geminiwatermark.io | ![p016 geminiwatermark.io – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-a.webp)<br>0 | ![p070 geminiwatermark.io – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-a.webp)<br>66.7 | ![p041 geminiwatermark.io – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-a.webp)<br>0 |
| geminiwatermarkremover.io | ![p016 geminiwatermarkremover.io – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-b.webp)<br>0 | ![p070 geminiwatermarkremover.io – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-b.webp)<br>66.7 | ![p041 geminiwatermarkremover.io – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-b.webp)<br>0 |
| gradually.ai | ![p016 gradually.ai – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-c.webp)<br>0 | ![p070 gradually.ai – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-c.webp)<br>50 | ![p041 gradually.ai – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-c.webp)<br>0 |

**Why 66.7 on `p070`?** Look below the crust in the geminiwatermark.io output. One pass found a faint sparkle by comparison (50), another found a grainy patch (50), and the third found neither (100). The mean is 66.7. [Pass a](judgments/2026-12-12/paired-a.txt#L72) · [Pass b](judgments/2026-12-12/paired-b.txt#L37) · [Pass c](judgments/2026-12-12/paired-c.txt#L7)

[All comparison panels (ZIP)](https://gemclean.app/benchmarks/gemini-visible-40/blind-crops.zip) · [Panel key](https://gemclean.app/benchmarks/gemini-visible-40/results.json)

Use each image’s `panelColumns` in the key to identify the tools. The letters in the panels are unrelated to the three review passes.

## Dataset v1 (2026-11-19)

We screened 100 candidates from Goku OpenLab’s Nano Banana Pro collection in a fixed pseudorandom order and kept 40 with a visible bottom-right sparkle. This measures removal on marked images. It cannot tell us how tools treat unmarked images or how often Gemini adds a watermark.

[Source and selection](datasets/README.md#dataset-v1-2026-11-19) · [Screening log](datasets/sampling.json) · [Run details](runs/2026-11-19-v1/run.json)

## Review of the November 19, 2026 run

On December 12, 2026 we applied the protocol to the saved outputs. The [original comparison](https://gemclean.app/blog/gemini-watermark-remover-benchmark) used human ratings. Those ratings do not enter these scores. The rubric was developed with exposure to these images.

The [primary assessment](judgments/2026-12-12/batch.json) detected 48 of 48 control presentations. A [repeat](judgments/2026-12-12/repeat/repeat.json) detected 40 of 48 and failed the per-queue threshold. The repeat matched 90 of 148 image scores exactly. The largest change in a method mean was 3.125 points. We retained the repeat for inspection and excluded it from the results. The control threshold was introduced after this finding.

## Recalculate the scores

From the repository root, run the following with Python 3.9 or newer.

```sh
python3 score.py
```

This recalculates the table offline from the recorded judgments. Run `python3 score.py --repeat 2026-12-12` to inspect the repeat and its control warning.

The published observations cover the 148 input-output pairs from this run within a larger shuffled review. They preserve the original order, codes and cues, with consecutive item numbers for this release. The other 12 responses reported no detection.

A fresh visual review requires the original files and the exact [scored views](judgments/2026-12-12/pairs.csv). The public panels are for inspection. For `p055`, color conversion changed some channel values by one level in the published input and one output.
