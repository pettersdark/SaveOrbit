"""Fetch the pinned official CLI and its legal notices with SHA-256 verification."""
from pathlib import Path
import hashlib
import io
import tarfile
import zipfile

from saveorbit.network import download

ROOT = Path(__file__).resolve().parents[1]
VERSION = '0.31.0'
ASSETS = {
    f'ludusavi-v{VERSION}-linux.tar.gz': '7322ff45d41eae7ae064a80d8c9ecccc5b8fb6fc090a603a66369cd4b054068d',
    f'ludusavi-v{VERSION}-legal.zip': '9fce11fc44942efdd5969928d89b106c229f9a041d7a713c424a6da981660ebf',
}


def main():
    vendor = ROOT / 'vendor'
    vendor.mkdir(exist_ok=True)
    for name, expected in ASSETS.items():
        target = vendor / name
        if not target.exists():
            download(f'https://github.com/mtkennerly/ludusavi/releases/download/v{VERSION}/{name}', target, 80 * 1024 * 1024)
        with target.open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != expected:
            raise RuntimeError(f'Checksum mismatch: {name}')
        if name.endswith('.tar.gz'):
            with tarfile.open(target) as archive:
                binary = archive.extractfile('ludusavi').read()
                (vendor / 'ludusavi').write_bytes(binary)
                (vendor / 'ludusavi').chmod(0o755)
        else:
            with zipfile.ZipFile(target) as archive:
                (vendor / 'ludusavi-legal.txt').write_bytes(archive.read(f'ludusavi-v{VERSION}-legal.txt'))
    # The official catalog is data, not executable code. Validate before bundling.
    from saveorbit.ludusavi import Ludusavi
    tool = Ludusavi(vendor / 'catalog-cache', str(vendor / 'ludusavi'))
    count = tool.update_catalog()
    (vendor / 'manifest.yaml').write_bytes((vendor / 'catalog-cache/manifest.yaml').read_bytes())
    download('https://raw.githubusercontent.com/mtkennerly/ludusavi-manifest/master/LICENSE', vendor / 'manifest-LICENSE.txt', 65536)
    print(f'Ludusavi {VERSION}; catalog entries: {count}')


if __name__ == '__main__':
    main()
