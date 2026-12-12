# Evaluation method

## What was tested

The [November 19, 2026 run](runs/2026-11-19-v1/run.json) compares four methods on one frozen [dataset](datasets/v1.csv). Each received the same 40 source files. Dates are in Singapore time. The historical records give the date for each method, without exact clock times.

| Method | Procedure |
| --- | --- |
| GemClean | Local PyTorch CPU inference in FP32 on a native 256 × 256 bottom-right patch. The run manifest identifies the checkpoint by SHA-256. |
| geminiwatermark.io | Public web interface, default settings. 39 batch outputs and one single-image output. |
| geminiwatermarkremover.io | Public web interface, default settings. 39 batch outputs and one single-image output. |
| gradually.ai | Public web interface, one file at a time. Four templates were preloaded and network requests were blocked during image processing. |

GemClean's local patch was placed back in the original corner. One hosted spot check on `p002` matched the local patch exactly. It establishes agreement for that one image only.

The [response table](runs/2026-11-19-v1/results.csv) contains 160 final responses, including 148 outputs and 12 explicit no-detection responses. The latter all came from gradually.ai. A file hash records the returned bytes, regardless of quality. For local GemClean it identifies the saved patch. Settings shared by a method are in the run manifest.

## What the judge sees

We evaluated only the native 384 × 384 bottom-right region. There was no clean reference. The score measures visible evidence in that region and says nothing about edits elsewhere, exact recovery of hidden pixels, processing speed or user acceptance.

On December 12, 2026 we applied [two fixed prompts](judge.json) to saved outputs in three passes, a, b and c. Each prompt and pass had a separate Codex context from the GPT-6 family. Exact model snapshot and sampling settings were unavailable. The model received numbered crops in shuffled batches without method names, case IDs, prior ratings or file paths.

- **Solo.** Can the judge see a four-point watermark in the output alone? `Y` requires at least three visible tips connected by concave sides around one center. A continuous outline or inverted shape can qualify. Isolated arcs and scattered dots do not. Otherwise record `N`.
- **Paired.** Compare the input and output. Record `T` for a matching tip with both curved sides, `F` for at least three corresponding tips forming a recognizable sparkle, or `N` for neither.
- **Damage.** Append `S` for new structural damage such as a broken stroke or erased edge. Append `P` for a bounded patch, smear or seam. Require distinct evidence for each defect. A residual watermark by itself is never counted again as damage.

Every positive finding includes a short visual cue. The rubric was developed with exposure to these cases. Human annotations and the [original November labels](https://gemclean.app/benchmarks/gemini-visible-40/results.json) do not enter the score.

## Scoring

| Solo | Paired | Base points per pass |
| --- | --- | ---: |
| Y | Any | 0 |
| N | T or F | 50 |
| N | N | 100 |

Each damage flag deducts half the base. For example, `N` with `TP` gives 25 points. Two distinct damage flags reduce the score to zero. A confirmed no-detection response or an unchanged displayed crop always scores zero because every input was marked. The latter rule applies to geminiwatermarkremover.io on `p085`. An unresolved processing error would leave the run incomplete.

Average the three passes for each case, then all 40 cases for each method. Round only for display. The range in the results table spans the three pass means. It is not a confidence interval.

### Worked example

In the [score table](runs/2026-11-19-v1/scores.csv), GemClean on `p002` received 100, 100 and 50. In pass c, [solo item 6](judgments/2026-12-12/solo-c.txt#L6) was `N`, while [paired item 148](judgments/2026-12-12/paired-c.txt#L148) was `F`. The three-pass mean was 83.33. The numbers in each cell identify lines in that pass's solo and paired files.

## Repeatability

The [primary batch](judgments/2026-12-12/batch.json) contains 148 distinct input-output pairs plus eight unchanged marked controls per queue. The published observations are the v1 slice of a larger shuffled assessment. They preserve the original order, codes and cues with consecutive item numbers for this release. Each pair is identified by the SHA-256 of the compact JSON array of its input and output hashes. Reuse requires matching file hashes and the same judge specification.

We repeated the same presentations in six fresh contexts. The [repeat](judgments/2026-12-12/repeat/repeat.json) matched 90 of 148 output means exactly. Three of four method means moved by at most three points. The largest absolute change was 3.125 points.

The primary assessment detected all 48 marked control presentations. The repeat detected 40. One paired context missed seven of its eight controls. We retained the repeat for inspection and excluded it from the main scores. After this finding we added a check requiring at least seven of eight controls per prompt and pass for new assessments. These checks assess within-family variation on these images. They do not establish agreement across models.

## Reproduction

**Recalculate the recorded scores.** The following commands use only the Python standard library. They verify pinned files, method coverage, observation codes, per-case scores and the table. The repeat command reports the known control warning.

```sh
python3 -B score.py
python3 -B score.py --run 2026-11-19-v1
python3 -B score.py --repeat 2026-12-12
python3 -B -m unittest
```

**Inspect the images.** The [anonymous panels](https://gemclean.app/benchmarks/gemini-visible-40/blind-crops.zip) contain one comparison per case. Each case's `panelColumns` in the [original records](https://gemclean.app/benchmarks/gemini-visible-40/results.json) maps shuffled letters to tools. Those letters are unrelated to the three passes here. The ZIP SHA-256 is `e8765cf0b8b576a100ab7dceda2ebf3aeab9a1f96e5c5dc88af1426ee7bd3273`.

**Repeat the visual assessment.** Exact replay requires matching original files and lossless views. The [view record](judgments/2026-12-12/pairs.csv) contains SHA-256 hashes of row-major sRGB crop bytes. The published individual input and geminiwatermark.io crops for `p055` differ from the scored views by at most one level per RGB channel after color conversion. The public panels support inspection, but cannot replace all the original evidence. Neither private weights nor full exports are distributed.

With Pillow and the exact evidence, `blind.py` prepares numbered folders for separate judges. Supply a CSV with columns `sha256,original,crop,black`, one row per original or export, using relative paths to the raw file and a metadata-free lossless RGB WebP crop. Leave `black` blank for v1. Keep image folders outside the repository.

```sh
python3 -B blind.py ../private/queues --prepare ../private/views.csv --replay 2026-12-12
```

**Rerun a method.** A new website test measures its deployment on the new test date. Save one response per input and method, preserve output fingerprints, and document any interface or method change. An assessment of the same stored files does not constitute a new tool run.
