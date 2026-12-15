# Gemini Visible Watermark Removal Benchmark

How well can a tool remove the Gemini sparkle without damaging nearby details? On **December 15, 2026**, the GemClean team tested four public websites, including our own, on the same 50 marked images.

[Dataset v1.1 (2026-12-15)](datasets/README.md) · [Evaluation Protocol (2026-12-12)](eval_protocol.md) · AI judge **GPT 6.3 Astra**

## Results

<!-- scores -->

| Method | Score / 100 ↑ | Zero-score images ↓ | No detection ↓ |
| --- | ---: | ---: | ---: |
| GemClean | 87.3 | 0 | 0 |
| geminiwatermark.io | 30.2 | 23 | 0 |
| geminiwatermarkremover.io | 23.3 | 27 | 0 |
| gradually.ai | 13.7 | 37 | 19 |

[Dataset v1.1](datasets/v1.1.csv) · [Run details](runs/2026-12-15-v1.1/run.json) · [Per-image scores](runs/2026-12-15-v1.1/scores.csv) · [Tool responses](runs/2026-12-15-v1.1/results.csv)

<!-- /scores -->

Higher scores mean less visible residue and less damage. **No detection** counts cases where the tool explicitly reported no watermark. Every input has one, so these cases are included in **zero-score images**.

Scores can change when the dataset changes, even if a tool stays the same. [Archived results](archive/README.md)

## How scoring works

The judge inspects the bottom-right 384 × 384 pixels at native resolution. A recognizable sparkle in the output alone earns 0 points. A trace visible only beside the input earns 50. No visible trace earns 100. New damage to structure or surface texture costs half the base score per category. Unchanged crops score zero. We average three blind passes per image, then weight all 50 images equally.

The sample includes 40 Nano Banana Pro and 10 Nano Banana 3 images. We show transparent images on both white and black and count each image once. These scores cover the marked corner only. They cannot tell us how the tools treat unmarked images. The rubric was developed with exposure to some of these images.

## Examples

| Method | p016 · Upholstery | p070 · Flatbread | p041 · Staircase |
| --- | :---: | :---: | :---: |
| Input | ![p016 Input – Sofa and rug](https://gemclean.app/benchmarks/gemini-visible-40/p016-input.webp) | ![p070 Input – Crust against black](https://gemclean.app/benchmarks/gemini-visible-40/p070-input.webp) | ![p041 Input – Glass stairs](https://gemclean.app/benchmarks/gemini-visible-40/p041-input.webp) |
| GemClean | 100 | 50 | 100 |
| geminiwatermark.io | 0 | 66.7 | 0 |
| geminiwatermarkremover.io | 0 | 66.7 | 0 |
| gradually.ai | 0 | 50 | 0 |

**Why did GemClean score 50 on `p070`?** No pass found a recognizable sparkle in the output alone. With the input beside it, all three found a faint dark tip below the crust. [Pass a](judgments/2026-12-15/paired-a.txt#L76) · [Pass b](judgments/2026-12-15/paired-b.txt#L31) · [Pass c](judgments/2026-12-15/paired-c.txt#L49)

## Verify the results

The four sites returned 181 images and 19 explicit no-detection responses. We [reviewed 90 new pairs](judgments/2026-12-15) and [reused 91 judgments](judgments/2026-12-12) where the input, output, displayed pixels and scoring rules matched exactly.

The initial paired review failed the control check. We discarded all three paired passes and repeated them with input and output side by side at native resolution. The six accepted queues detected all 48 control presentations. See the [run record](runs/2026-12-15-v1.1/run.json) and [fixed prompts](judge.json).

Run this command from the repository root with Python 3.9 or newer to recalculate the scores offline from the saved observations.

```sh
python3 score.py --run 2026-12-15-v1.1
```

In the [per-image scores](runs/2026-12-15-v1.1/scores.csv), each pass lists the solo item number and code followed by the paired item number and code. The batch date identifies the observation files. A fresh visual review requires the original files and matching crop hashes.
