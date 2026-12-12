# Gemini Visible Watermark Removal Benchmark

How well can a tool remove the Gemini sparkle without damaging nearby details? The GemClean team compares tools on the same images using blind AI review and a [fixed scoring rubric](#how-scoring-works).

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

An AI judge sees only the bottom-right 384 × 384 pixels at native resolution. We shuffle the crops and hide tool names. One check shows the output alone. A separate check pairs it with the input. A script converts their observations into points.

| What the judge sees | Base points |
| --- | ---: |
| A recognizable sparkle in the output alone | 0 |
| A matching trace only when comparing the output with the input | 50 |
| Neither check finds evidence of the watermark in the output | 100 |

Two kinds of **new damage** each cost half the base points. One is a broken detail, such as a missing stroke in a letter. The other is a visible patch, smear or seam. A trace visible only by comparison plus a new patch earns **25 points**. Unchanged crops always earn zero.

We average three blind passes per image, then average across all images, including zeros. The result is a **mean quality score** out of 100. Small differences can reflect [variation between judgments](METHOD.md#repeatability).

[Full rubric](METHOD.md#what-the-judge-sees) · [Judge prompts](judge.json) · [Recorded observations](judgments/2026-12-12)

## Examples

Open a crop to inspect it at full size. The numbers below the outputs are three-pass means.

| Method | p016 · Upholstery | p070 · Flatbread | p041 · Staircase |
| --- | :---: | :---: | :---: |
| Input | ![p016 Input – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-input.webp) | ![p070 Input – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-input.webp) | ![p041 Input – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-input.webp) |
| GemClean | ![p016 GemClean – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-gemclean.webp)<br>100 | ![p070 GemClean – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-gemclean.webp)<br>16.7 | ![p041 GemClean – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-gemclean.webp)<br>0 |
| geminiwatermark.io | ![p016 geminiwatermark.io – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-a.webp)<br>0 | ![p070 geminiwatermark.io – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-a.webp)<br>66.7 | ![p041 geminiwatermark.io – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-a.webp)<br>0 |
| geminiwatermarkremover.io | ![p016 geminiwatermarkremover.io – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-b.webp)<br>0 | ![p070 geminiwatermarkremover.io – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-b.webp)<br>66.7 | ![p041 geminiwatermarkremover.io – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-b.webp)<br>0 |
| gradually.ai | ![p016 gradually.ai – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-tool-c.webp)<br>0 | ![p070 gradually.ai – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-tool-c.webp)<br>50 | ![p041 gradually.ai – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-tool-c.webp)<br>0 |

**Why 66.7 on `p070`?** Look below the crust in the geminiwatermark.io output. One pass found a faint sparkle by comparison (50), another found a grainy patch (50), and the third found neither (100). The mean is 66.7. [See the three readings](METHOD.md#worked-example)

[All comparison panels (ZIP)](https://gemclean.app/benchmarks/gemini-visible-40/blind-crops.zip) · [How to identify the tools](METHOD.md#reproduction)

## Dataset v1

We screened 100 candidates from Goku OpenLab’s Nano Banana Pro collection in a fixed pseudorandom order and kept 40 with a visible bottom-right sparkle. This measures removal on marked images. It cannot tell us how tools treat unmarked images or how often Gemini adds a watermark.

[Source and selection](datasets/README.md) · [Screening log](datasets/sampling.json) · [Test conditions](METHOD.md#what-was-tested)

## Recalculate the scores

From the repository root, run the following with Python 3.9 or newer.

```sh
python3 score.py
```

This checks the saved observations and recalculates the scores offline. [Repeating the visual review](METHOD.md#reproduction) also requires the original files and model access.
