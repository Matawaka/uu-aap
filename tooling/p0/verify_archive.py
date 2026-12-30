"""Check P0 research archive identity, never promote an experiment's outcome."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path('research/related-work-novelty-boundary-2025-2026')
# Run 34217497382 failed the ownership gate. This is the original observation,
# including its inconclusive predecessor records and the NONPASS result.
EXPECTED = [
    "8f239afa971b605d52da04dead820a9b99b22988",
    "2c25534012479a177c32b71eea4b2322be34cc98",
    "0efd3b257f958411c60e5ee0d36383748562a1ca",
    "27c4c9abdd9e6b9d74ad63d6d01ff5efaa43a2b1",
    "d735e56df71952bbd98f09b2d8884db44d511f0b",
    "9372de8b191fd4d4a024e16723556eba097e2cfc",
    "9771bd009efc930df5b42e1c9fb5a870a68dc3a5",
    "8bd96e94cdc71be82a97bd550686478e9a4b2d5b",
    "d409b43debc532a1423092200661b8a823990eda",
    "65999dd76af39c79872131231355b3655c52573d",
    "debdd1d7544cda852ea16214d4685cfb79d881b3",
    "82548649f877fb6ba1d405aec239f2a88c3a5997",
    "434414badeea8ffdaa05e827c9212bd10a2dc0ca",
    "42efaef1126466e21207429c7494b4e6cb44cea4",
    "c9d6fc3dc8b54e68fc707cd8ec4abb5f57960a39",
    "3950d8778ec8812e21941cd12fbde2d2773ab3bd",
    "51453d6f8b8816eeee53ebdf27a025e93409fad6",
    "127d90ca9c09dad49e017b3c91fe546ac3c2f693",
    "5a868b26429fdd0dddccf55ef5bdae8b2c638404"
]

def git(*args):
    return subprocess.check_output(['git', *args], text=True).strip()

def check():
    count = 0
    for v, tree in enumerate(EXPECTED, 1):
        path = ROOT / f'v0.{v}'
        if not path.exists():
            continue
        if v != count + 1 or git('rev-parse', f'HEAD:{path}') != tree:
            raise SystemExit(f'Unexpected archive version or bytes at {path}')
        count = v
    if count < 1:
        raise SystemExit('Missing baseline')
    if len(sys.argv) > 1 and count != int(sys.argv[1]):
        raise SystemExit('Incomplete archive')
    if count >= 13:
        path = ROOT / 'v0.13'
        for name in ['results.json', 'qualification-receipt.json']:
            record = json.loads((path / name).read_bytes())
            if (record['audit_execution'], record['compatibility']) != ('COMPLETED', 'NONPASS'):
                raise SystemExit('v0.13 negative finding changed')
        for script in ('namespace_audit.py', 'validate_qualification.py'):
            subprocess.run([sys.executable, '-B', str(path / script), '--self-test'], check=True)
        print('v0.13: NONPASS; ownership conflict blocks qualification; historical run 34217497382')
    print(f'{count} contiguous archived research trees verified. No fresh experiment or qualification.')

if __name__ == '__main__':
    check()
