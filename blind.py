"""Prepare local anonymous queues for new pairs or replay a recorded batch. No model calls."""
import argparse
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from score import (ROOT, PASSES, STAGES, FILES, as_csv, check, load_runs, observations,
                   queue, read_batch, rows, sha)


def canonical_views(original, transparent):
    # New batches require full images. A historical replay uses the pinned view hashes.
    from io import BytesIO
    from PIL import Image, ImageCms, ImageOps
    with Image.open(original) as im:
        source = ImageOps.exif_transpose(im)
        w, h = source.size
        check(w >= 384 and h >= 384 and getattr(im, 'n_frames', 1) == 1, f'Invalid dimensions: {original}')
        roi = source.crop((w-384, h-384, w, h)).convert('RGBA')
        if im.info.get('icc_profile'):
            profile = ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile']))
            roi = ImageCms.profileToProfile(roi, profile, ImageCms.createProfile('sRGB'))
        backgrounds = ['white', 'black'] if transparent else ['white']
        return [sha256(Image.alpha_composite(Image.new('RGBA', roi.size, bg), roi)
                       .convert('RGB').tobytes()).hexdigest() for bg in backgrounds]


def get_views(index, keys, replay=False):
    from PIL import Image
    data = rows(index)
    lookup = {r['sha256']: r for r in data}
    check(len(lookup) == len(data), 'Duplicate view index entries')
    paths, hashes = {}, {}
    for src, dst, transparent in keys.values():
        for raw in (src, dst):
            if raw in paths:
                check(len(paths[raw]) == 1 + transparent, 'Inconsistent matte count')
                continue
            r = lookup[raw]
            check(sha(index.parent / r['original']) == raw and bool(r['black']) == transparent,
                  f'Wrong original or missing matte: {raw}')
            paths[raw] = [index.parent / r[f] for f in ('crop', 'black') if r[f]]
            hashes[raw] = []
            for path in paths[raw]:
                check(path.read_bytes()[12:16] == b'VP8L', f'Use a lossless WebP with no metadata: {path}')
                with Image.open(path) as im:
                    check(im.size == (384, 384) and im.mode == 'RGB' and im.format == 'WEBP'
                          and not any(im.info.get(tag) for tag in ('exif', 'xmp', 'icc_profile')), str(path))
                    hashes[raw].append(sha256(im.tobytes()).hexdigest())
            if not replay:
                check(hashes[raw] == canonical_views(index.parent / r['original'], transparent),
                      f'Crop does not match original: {raw}')
    return paths, hashes


def packet_hash(out):
    # Index only the generated panels, prompts and map, never judge replies.
    files = [out / 'pairs.csv', out / 'judge.sha256']
    for stage in STAGES:
        for p in PASSES:
            files.extend(sorted((out / f'{stage}-{p}').iterdir()))
    return sha256(json.dumps([(str(f.relative_to(out)), sha(f)) for f in files]).encode()).hexdigest()


def prepare(index, out, replay):
    _, wanted = load_runs()
    cache, _ = observations(wanted)
    keys = {k: item for k, item in wanted.items()
            if (cache.get(k) or (None,))[0] == replay}
    check(keys, 'No outstanding pairs or invalid replay batch')
    paths, hashes = get_views(index, keys, replay=bool(replay))
    table = [dict(input_sha256=src, output_sha256=dst, before=' '.join(hashes[src]),
                  after=' '.join(hashes[dst])) for src, dst, _ in sorted(keys.values())]
    if replay:
        check(rows(ROOT / 'judgments' / replay / 'pairs.csv') == table, 'Replay view mismatch')
    spec = json.loads((ROOT / 'judge.json').read_text(encoding='utf-8'))
    out.mkdir()
    (out / 'pairs.csv').write_bytes(as_csv(table).encode())
    (out / 'judge.sha256').write_text(sha(ROOT / 'judge.json'), encoding='utf-8')
    for stage in STAGES:
        for p in PASSES:
            folder = out / f'{stage}-{p}'
            folder.mkdir()
            (folder / 'prompt.txt').write_text(spec[f'{stage}_prompt'] + '\n', encoding='utf-8')
            for n, (role, k) in enumerate(queue(keys, p, stage), 1):
                src, dst = (k, k) if role == 'control' else keys[k][:2]
                for v, (before, after) in enumerate(zip(paths[src], paths[dst])):
                    stem = f'{n:03}-{v}'
                    if stage == 'paired':
                        copyfile(before, folder / (stem + 'i.webp'))
                        stem += 'o'
                    copyfile(after, folder / (stem + '.webp'))
    (out / 'packet.sha256').write_text(packet_hash(out), encoding='utf-8')
    print(f'{len(keys)} pairs prepared. Keep the entire directory private.')


def seal(out, judged_on):
    _, wanted = load_runs()
    known_views = {}
    cache, _ = observations(wanted, known_views)
    check((out / 'judge.sha256').read_text(encoding='utf-8') == sha(ROOT / 'judge.json'), 'Prompt changed')
    check((out / 'packet.sha256').read_text(encoding='utf-8') == packet_hash(out), 'Queue or image changed')
    batch = out / 'records'
    check(not batch.exists(), 'Use a fresh records directory')
    files = {f: sha(out / f) for f in FILES}
    meta = dict(judged_on=date.fromisoformat(judged_on).isoformat(),
                judge_sha256=sha(ROOT / 'judge.json'), files=files)
    with TemporaryDirectory(dir=out) as stage:
        temp = Path(stage)
        for f in FILES:
            copyfile(out / f, temp / f)
        (temp / 'batch.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
        read_batch(temp, wanted, cache, known_views)
        check(cache.keys() == wanted.keys(), 'Outstanding judgments remain')
        temp.rename(batch)
    print('Validated new observations. Review records/ before copying it to judgments/<batch>.')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('directory', type=Path, help='Private working directory outside this repository')
    mode = cli.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', type=Path, metavar='VIEWS_CSV')
    mode.add_argument('--seal', metavar='YYYY-MM-DD', help='Validate recorded responses for a new batch')
    cli.add_argument('--replay', metavar='BATCH', help='Recreate one existing batch with --prepare')
    args = cli.parse_args()
    check(not args.directory.resolve().is_relative_to(ROOT), 'Keep image queues outside the repository')
    if args.prepare:
        prepare(args.prepare, args.directory, args.replay)
    else:
        check(not args.replay, 'Replay cannot add judgments')
        seal(args.directory, args.seal)
