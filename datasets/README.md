# Dataset v1.1 (2026-12-15)

[Download the 50-image manifest](v1.1.csv) · [Previous snapshot](#dataset-v1-2026-11-19)

All 50 images have a visible four-point Gemini mark near the bottom right. The date identifies the dataset snapshot. Each row links to the source and records the exact file hash, dimensions, format and background. The images remain on their original hosts.

| Source model | Opaque | Transparent | Total |
| --- | ---: | ---: | ---: |
| Nano Banana Pro | 40 | 0 | 40 |
| Nano Banana 3 | 8 | 2 | 10 |
| **Total** | **48** | **2** | **50** |

## Finding the exact files

1. Download the file at `source_image` when available.
2. For `banana-laptop` and `market-poster`, the host uses expiring links. Open `source_page`, find the single image matching the CSS selector in `image_selector`, and download its current `src`.
3. Check the downloaded bytes against `input_sha256` before use. Report unavailable files or hash mismatches. Resizing or re-encoding creates a different input.

## Nano Banana 3 selection

We selected ten examples from five public posts to cover different creators, subjects and backgrounds. We kept two transparent images and replaced two examples from the most frequent source after an initial pilot. Some examples had already been tested. This small, deliberately selected sample cannot establish how often watermarks appear.

| Source | Examples | Images |
| --- | --- | ---: |
| [Gaurav Tiwari](https://gauravtiwari.org/nano-banana-3/) | Coffee bag, shoe, transparent product cutout and logo | 4 |
| [Bomb on FMKorea](https://www.fmkorea.com/10639887275) | Illustrated scenes with Korean text | 3 |
| [FMKorea restaurant post](https://www.fmkorea.com/10640064114) | Food photography | 1 |
| [Haebwatda AI](https://haebwatda-ai.tistory.com/47) | Edited sticker preview on a rendered background | 1 |
| [IT Briefing](https://itbriefing.tistory.com/88) | Article cover with a flea market poster on the right | 1 |

Model names follow the publishers’ descriptions. The files are web versions whose original Gemini exports could not be verified. The poster retains the surrounding layout, so its mark sits farther from the edge. No clean reference images are provided.

The 40 Nano Banana Pro files retain their original case IDs and hashes. Their selection is documented below.

## Dataset v1 (2026-11-19)

The [40-row manifest](v1.csv) identifies the exact input bytes used on November 19, 2026. Each row contains a stable case ID, source page and file URL, SHA-256, dimensions, format, background and original screening rank. All 40 files are opaque. There are 39 JPEG files and one WebP file.

### Nano Banana Pro selection

We used the [Goku OpenLab Nano Banana Pro collection](https://huggingface.co/datasets/Goku-OpenLab/nano-banana-pro-prompts-datasets/tree/e1ae20e69bdbfd8091d55dfa92aea052cda71712/nano-banana-pro/images). Model attribution follows the dataset publisher. The sample unit is one image path. A prompt may have multiple images.

1. Start with 37,133 eligible image paths in the pinned revision. Exclude 422 paths screened previously, leaving 36,711.
2. Sort the remaining paths by the SHA-256 of the UTF-8 string `seed:sourcePath`. The seed was `gemclean-public-holdout-v1-20261119`.
3. Inspect inputs in that order for a visible Gemini sparkle at the bottom right. Keep every confirmed positive until the 40th is found. The last retained candidate was rank 100. Case IDs preserve those ranks, so gaps are expected.

| Screening decision | Candidates |
| --- | ---: |
| Visible Gemini mark at bottom right | 40 |
| No confirmed visible Gemini mark | 45 |
| Unclear mark | 6 |
| Other mark | 3 |
| File unavailable | 6 |
| **Total** | **100** |

The [screening log](sampling.json) records the revision, order, counts and individual decisions. The 100 recorded ranks and the retained hashes can be checked directly. Reconstructing the full candidate pool would also require the earlier exclusion list, which is outside this release.

Goku OpenLab declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for its Nano Banana Pro collection. This attribution applies only to that collection.

[Benchmark](../README.md) · [Evaluation Protocol (2026-12-12)](../eval_protocol.md)
