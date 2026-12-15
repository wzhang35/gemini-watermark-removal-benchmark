# Evaluation Protocol (2026-12-12)

This protocol measures two visible defects in images with a known four-point watermark. **Can you still see the mark? Did removing it damage nearby content?** Each image earns 0–100 points. Higher is better.

The date identifies the scoring rules. A benchmark records its own test date, input set, methods and results separately.

## What the judge sees

Use the same marked source files for every method. Show the bottom-right **384 × 384 pixels at native resolution**, aligned to the same coordinates before and after processing. For transparent images, show both white and black backgrounds. Count a defect visible on either background once.

The judge has no clean reference. Only visible evidence in the crop counts. The score cannot establish what was under the watermark or whether content elsewhere in the image changed.

## Blind review

Shuffle and number the crops. Hide filenames, case IDs, method names and earlier judgments. Run each of the two [fixed prompts](judge.json) in three independent contexts, for six contexts in total. The judge records observations and a short visual cue for each positive finding. A [script](score.py) assigns points.

| Check | Evidence | Code |
| --- | --- | --- |
| Output alone | At least three tips joined by concave sides around a common center | `Y` |
| Output alone | No recognizable four-point mark | `N` |
| Input beside output | At least three matching tips form a recognizable mark | `F` |
| Input beside output | At least one matching tip with two curved sides meeting at a point, unless `F` applies | `T` |
| Input beside output | No matching tip | `N` |

A faint outline or a mark with reversed contrast counts if its shape is visible without enhancement. Scattered dots, isolated arcs and the expected location alone are insufficient.

During the paired check, append `S` for new **structural damage**, such as a broken letter or displaced edge. Append `P` for a new **surface defect**, such as a bounded smear, patch or seam. Use both flags only for distinct defects. A residual mark alone does not count as damage.

## Scoring

| Output alone | Paired check | Base points per pass |
| --- | --- | ---: |
| `Y` | Any | 0 |
| `N` | `T` or `F` | 50 |
| `N` | `N` | 100 |

Each damage flag deducts half the **original** base points. Two flags reduce the score to zero. A confirmed no-detection response or a crop unchanged across all displayed views scores zero. An unresolved processing error leaves the benchmark incomplete.

Average the three pass scores for each image, then average the image scores with equal weight, including zeros. Round only for display. Report the mean, the number of zero-score images and the number of no-detection responses separately.

### Worked example

Suppose the mark is invisible in the output alone in all three passes. In the paired check, the first pass finds a matching tip and a new smear (`TP`, 25 points), the second finds only the tip (`T`, 50), and the third finds neither (`N`, 100). The image earns **58.33** points after rounding.

## Repeatability

Mix eight unchanged marked inputs into each review queue as controls. Require at least seven detections in **each** queue. If there are fewer than eight distinct marked inputs with outputs, use all of them and require every control to be detected. A detection is `Y` in the solo check or `T` or `F` in the paired check. Investigate a failed check before accepting a batch. Exclude controls from the score.

Record the protocol revision, judge specification, input and output file hashes, displayed crop hashes, and per-pass observations. Reuse a judgment only for the same input, output, views and scoring rules. A fresh review may differ even when the images are identical. Keep repeat assessments separate from the original scores.

The [judge specification](judge.json) fixes the prompts, queue ordering and model family. The exact model snapshot and sampling parameters are unavailable.
