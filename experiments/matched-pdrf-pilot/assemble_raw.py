"""Reassemble and verify the recorded raw-output ZIP from its saved parts."""
import argparse
import hashlib
import json
from pathlib import Path


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--results', type=Path, default=Path(__file__).resolve().parent / 'results')
    args = parser.parse_args()
    manifest = json.loads((args.results / 'raw_archive_manifest.json').read_text())
    target = args.results / manifest['archive']
    if target.exists():
        assert digest(target) == manifest['sha256'], 'Existing archive differs; leave it untouched.'
        print('Existing raw archive verified:', target)
        return
    temporary = target.with_suffix('.zip.tmp')
    with temporary.open('wb') as output:
        for part in manifest['parts']:
            path = args.results / part['file']
            assert path.stat().st_size == part['bytes']
            assert digest(path) == part['sha256'], part['file']
            with path.open('rb') as stream:
                for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                    output.write(chunk)
    assert temporary.stat().st_size == manifest['bytes']
    assert digest(temporary) == manifest['sha256']
    temporary.replace(target)
    print('Raw archive assembled and verified:', target)


if __name__ == '__main__':
    main()
