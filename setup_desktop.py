"""Prepare the teaching project on the user's Desktop; standard library only.

Run after git clone: python setup_desktop.py
Optional: python setup_desktop.py --repo https://github.com/OWNER/REPO.git --install
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tempfile


def desktop_path():
    if os.name == 'nt':
        import winreg
        # Honors redirected/OneDrive Desktop locations.
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders') as key:
            value = winreg.QueryValueEx(key, 'Desktop')[0]
        return Path(os.path.expandvars(value)).expanduser()
    return Path.home()/'Desktop'


def checked_relative(name):
    relative = PurePosixPath(name)
    if (not isinstance(name, str) or not relative.parts or relative.is_absolute()
            or '..' in relative.parts or '\\' in name or ':' in name):
        raise ValueError('Invalid manifest path.')
    return Path(*relative.parts)


def payload_sha256(path):
    """Stable across Git's LF/CRLF text checkout; binary bytes stay exact."""
    data = Path(path).read_bytes()
    try:
        data.decode('utf-8')
    except UnicodeDecodeError:
        pass
    else:
        data = data.replace(b'\r\n', b'\n')
    return hashlib.sha256(data).hexdigest()


def prepare(source, desktop):
    manifest = json.loads((source/'project_manifest.json').read_text(encoding='utf-8'))
    # Validate the full payload before creating the destination.
    for name, digest in manifest['files'].items():
        path = source/checked_relative(name)
        if path.is_symlink() or source.resolve() not in path.resolve().parents:
            raise ValueError('Payload paths must remain inside the teaching project.')
        if payload_sha256(path) != digest:
            raise ValueError('File checksum differs from manifest: ' + name)
    desktop.mkdir(parents=True, exist_ok=True)
    base = desktop/'HE_Shell_and_Tube_Generator'
    destination = base
    suffix = 1
    while True:
        try:
            destination.mkdir()  # Never merge into or replace an existing folder.
            break
        except FileExistsError:
            destination = desktop/(base.name + '_' + str(suffix))
            suffix += 1
    for name in manifest['files']:
        relative = checked_relative(name)
        target = destination/relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source/relative, target)
    shutil.copyfile(source/'project_manifest.json', destination/'project_manifest.json')
    shutil.copyfile(destination/'.env.example', destination/'.env')
    return destination


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', help='Optional Git repository URL; otherwise use the adjacent educational_agent folder.')
    parser.add_argument('--ref', help='Optional branch or tag, used only with --repo.')
    parser.add_argument('--desktop', type=Path, help='Override Desktop destination (also useful for verification).')
    parser.add_argument('--install', action='store_true', help='Create .venv and install requirements; needs internet.')
    parser.add_argument('--launch', action='store_true', help='Start the web interface after preparing dependencies.')
    parser.add_argument('--no-open', action='store_true', help='Skip opening the resulting folder.')
    args = parser.parse_args()
    if sys.version_info < (3, 12):
        parser.error('Python 3.12 or newer is required by the complete UI source.')
    if args.ref and not args.repo:
        parser.error('--ref requires --repo.')
    # TemporaryDirectory removes only the clone directory it owns, never user files.
    with tempfile.TemporaryDirectory(prefix='he_agent_download_') as temp:
        source = Path(__file__).resolve().parent/'educational_agent'
        if args.repo:
            if not shutil.which('git'):
                parser.error('Install Git before using --repo.')
            # Avoid git option injection; accept only explicit HTTPS/SSH URLs.
            if not args.repo.startswith(('https://', 'ssh://', 'git@')):
                parser.error('Use an HTTPS or SSH Git repository URL.')
            clone = Path(temp)/'repository'
            command = ['git', 'clone', '--depth', '1']
            if args.ref:
                command += ['--branch', args.ref]
            subprocess.run(command + ['--', args.repo, str(clone)], check=True)
            manifests = [p for p in clone.rglob('project_manifest.json')
                         if p.parent.name == 'educational_agent' and '.git' not in p.parts]
            if len(manifests) != 1:
                parser.error('Expected one educational_agent/project_manifest.json in the repository.')
            source = manifests[0].parent
        destination = prepare(source, (args.desktop or desktop_path()).resolve())
    print('Prepared: ' + str(destination))
    if args.install or args.launch:
        subprocess.run([sys.executable, '-m', 'venv', str(destination/'.venv')], check=True)
        python = destination/'.venv'/('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
        subprocess.run([str(python), '-m', 'pip', 'install', '-r', str(destination/'requirements.txt')], check=True)
    if not args.no_open:
        if os.name == 'nt':
            os.startfile(str(destination))
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', str(destination)])
        elif shutil.which('xdg-open'):
            subprocess.Popen(['xdg-open', str(destination)])
    if args.launch:
        subprocess.run([str(python), str(destination/'server.py')], cwd=destination, check=True)
    else:
        print('Next: configure .env for live mode, or run the demo with server.py after installing requirements.')


if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        print('Setup failed: ' + str(error), file=sys.stderr)
        sys.exit(1)
