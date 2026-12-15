# Dataset v1

The [40-row manifest](v1.csv) identifies the exact input bytes used on November 19, 2026. Each row contains a stable case ID, source page and file URL, SHA-256, dimensions, format, background and original screening rank. All 40 files are opaque. There are 39 JPEG files and one WebP file.

## Source and selection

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

## Use the files

Follow each row's `source_image` URL and compare the unmodified download with `input_sha256`. A resized, recompressed or re-encoded file is a different input. If the file is unavailable or its digest differs, record the discrepancy before running a method.

Goku OpenLab declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) for the source dataset. This repository links to the original host and includes no full-resolution images. No watermark-free reference was available for these cases.

[Results](../README.md) · [Evaluation Protocol (2026-12-12)](../METHOD.md)
