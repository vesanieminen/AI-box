#!/usr/bin/env python3
"""Download a pinned Strata model manifest sequentially, preserving disk headroom."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--status', type=Path, required=True)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    required_mount = manifest.get('required_mount')
    if required_mount and not os.path.ismount(required_mount):
        raise RuntimeError(f'Required model SSD is not mounted: {required_mount}')
    verified = {}
    status = {'state': 'running', 'completed': []}

    def save(**fields):
        status.update(fields, updated_at=time.time())
        args.status.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.status.with_suffix('.tmp')
        temporary.write_text(json.dumps(status, indent=2) + '\n')
        temporary.replace(args.status)
        print(json.dumps(fields), flush=True)

    def digest(path):
        with path.open('rb') as stream:
            return hashlib.file_digest(stream, 'sha256').hexdigest()

    try:
        for model in manifest['order']:
            directory = Path(model['directory']).expanduser()
            directory.mkdir(parents=True, exist_ok=True)
            save(model=model['model'])
            for item in model['files']:
                target = directory / item['name']
                save(file=str(target), expected_bytes=item['bytes'])
                if target.exists():
                    if target.stat().st_size != item['bytes'] or digest(target) != item['sha256']:
                        raise RuntimeError(f'Existing file failed verification: {target}')
                elif (item['sha256'] in verified
                      and verified[item['sha256']].stat().st_dev == directory.stat().st_dev):
                    os.link(verified[item['sha256']], target)
                else:
                    partial = target.with_suffix(target.suffix + '.partial')
                    current = partial.stat().st_size if partial.exists() else 0
                    if current > item['bytes']:
                        raise RuntimeError(f'Oversized partial file: {partial}')
                    usage = shutil.disk_usage(directory)
                    reserve = int(usage.total * manifest['reserve_free_fraction'])
                    if usage.free - (item['bytes'] - current) < reserve:
                        raise RuntimeError(f'Download would breach 20% free space: {target}')
                    subprocess.run([
                        'curl', '--fail', '--location', '--silent', '--show-error',
                        '--retry', '8', '--retry-all-errors', '--retry-delay', '10',
                        '--connect-timeout', '30', '--speed-limit', '1024',
                        '--speed-time', '120', '--continue-at', '-',
                        '--output', str(partial), item['url'],
                    ], check=True)
                    if partial.stat().st_size != item['bytes'] or digest(partial) != item['sha256']:
                        raise RuntimeError(f'Download failed verification: {partial}')
                    partial.replace(target)
                verified[item['sha256']] = target
                save(verified_file=str(target))
            status['completed'].append(model['model'])
            save(completed=status['completed'])
        save(state='complete')
    except Exception as error:
        save(state='failed', error=str(error))
        raise


if __name__ == '__main__':
    main()
