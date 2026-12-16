# Gemini Visible Watermark Removal Benchmark

How well can a tool remove the Gemini sparkle without damaging nearby details? On **December 15, 2026**, the [GemClean team](https://gemclean.app/) tested four public websites, including our own, on the same 50 marked images.

[Dataset v1.1 (2026-12-15)](datasets/README.md) · [Evaluation Protocol (2026-12-12)](eval_protocol.md) · AI judge **GPT 6.3 Astra**

## Results

<!-- scores -->

| Method | Score / 100 ↑ | Zero-score images ↓ | No detection ↓ |
| --- | ---: | ---: | ---: |
| [GemClean](https://gemclean.app/) | 87.3 | 0 | 0 |
| [geminiwatermark.io](https://geminiwatermark.io/) | 30.2 | 23 | 0 |
| [geminiwatermarkremover.io](https://geminiwatermarkremover.io/) | 23.3 | 27 | 0 |
| [gradually.ai](https://www.gradually.ai/en/gemini-watermark-remover/) | 13.7 | 37 | 19 |

[Dataset v1.1](datasets/v1.1.csv) · [Run details](runs/2026-12-15-v1.1/run.json) · [Per-image scores](runs/2026-12-15-v1.1/scores.csv) · [Tool responses](runs/2026-12-15-v1.1/results.csv)

<!-- /scores -->

Higher scores mean less visible residue and less damage. **No detection** counts cases where the tool explicitly reported no watermark. Every input has one, so these cases are included in **zero-score images**.

Scores can change when the dataset changes, even if a tool stays the same. [Archived results](archive/README.md)

## How scoring works

The judge inspects the bottom-right 384 × 384 pixels at native resolution. A recognizable sparkle in the output alone earns 0 points. A trace visible only beside the input earns 50. No visible trace earns 100. New damage to structure or surface texture costs half the base score per category. Unchanged crops score zero. We average three blind passes per image, then weight all 50 images equally.

The sample includes 40 Nano Banana Pro and 10 Nano Banana 3 images. We show transparent images on both white and black and count each image once. These scores cover the marked corner only. They cannot tell us how the tools treat unmarked images. The rubric was developed with exposure to some of these images.

## Examples

Read each row from left to right. Find the sparkle in the input, then check the same spot in the four outputs. **Can you still trace its points? Does the surrounding pattern continue naturally?** The numbers are three-pass scores out of 100 for that image.

### 1. A hollow outline still counts · `p041`

![Floor below the stairs. GemClean 100, geminiwatermark.io 0, geminiwatermarkremover.io 0, gradually.ai 0.](examples/p041.svg)

Look just below the curved base of the stairs. GemClean leaves a smooth floor. The next two outputs lose the white fill but keep a speckled four-point outline. The last retains a solid sparkle. All three shapes were recognizable without the input in every pass.

### 2. Removing the mark can blur the pattern · `p100`

![Carpet. GemClean 50, geminiwatermark.io 66.7, geminiwatermarkremover.io 50, gradually.ai 50.](examples/p100.svg)

Follow the orange stripe from the left. All three passes flagged a [teal smear](judgments/2026-12-15/paired-a.txt#L78) in GemClean’s output, cutting its score to **50**. For geminiwatermark.io, two passes found a faint tip beside the input and one found no defect. Those scores of 50, 50 and 100 average **66.7**.

### 3. A faint trace can be hard to spot · `p086`

![Sea foam. GemClean 100, geminiwatermark.io 50, geminiwatermarkremover.io 0, gradually.ai 0.](examples/p086.svg)

Look to the right of the white foam. No pass found a trace or new damage in GemClean’s output. In the next output, the judge picked up the fine striped shape only when comparing with the input. In the last two, the dotted outline was recognizable in the outputs alone.

These examples illustrate specific scoring decisions. Each figure enlarges the bottom-right 112 × 112 pixels of the 384 × 384 crops used for judging. [Original images and attribution](datasets/README.md#nano-banana-pro-selection) · [Goku OpenLab](https://huggingface.co/datasets/Goku-OpenLab/nano-banana-pro-prompts-datasets) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · [All per-image scores](runs/2026-12-15-v1.1/scores.csv)

## Verify the results

The four sites returned 181 images and 19 explicit no-detection responses. We [reviewed 90 new pairs](judgments/2026-12-15) and [reused 91 judgments](judgments/2026-12-12) where the input, output, displayed pixels and scoring rules matched exactly.

The initial paired review failed the control check. We discarded all three paired passes and repeated them with input and output side by side at native resolution. The six accepted queues detected all 48 control presentations. See the [run record](runs/2026-12-15-v1.1/run.json) and [fixed prompts](judge.json).

Run this command from the repository root with Python 3.9 or newer to recalculate the scores offline from the saved observations.

```sh
python3 score.py --run 2026-12-15-v1.1
```

In the [per-image scores](runs/2026-12-15-v1.1/scores.csv), each pass lists the solo item number and code followed by the paired item number and code. The batch date identifies the observation files. A fresh visual review requires the original files and matching crop hashes.
