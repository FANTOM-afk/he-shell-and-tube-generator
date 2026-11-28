"""Rehash the explicit public teaching payload after editing; never gather secrets."""
import argparse
import json
from pathlib import Path
from setup_desktop import checked_relative, payload_sha256


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--add', action='append', default=[], help='Explicit relative file to add inside educational_agent.')
    args = parser.parse_args()
    base = Path(__file__).resolve().parent
    project = base/'educational_agent'
    path = project/'project_manifest.json'
    manifest = json.loads(path.read_text(encoding='utf-8'))
    names = sorted(set(manifest['files']) | set(args.add))
    files = {}
    for name in names:
        relative = checked_relative(name)
        if (any(p in ('.git', '.venv', 'output', '__pycache__') for p in relative.parts)
                or relative.name.startswith('.env') and relative.name != '.env.example'
                or relative.name == 'project_manifest.json'):
            raise ValueError('Excluded from public payload: ' + name)
        source = project/relative
        if source.is_symlink() or project.resolve() not in source.resolve().parents:
            raise ValueError('File must remain inside educational_agent: ' + name)
        files[name] = payload_sha256(source)
    for language in ('FA', 'EN'):
        guide_name = f'ROADMAP_{language}.md'
        guide = project/guide_name
        installed_guide = (base/'docs'/guide_name).read_text(encoding='utf-8')
        installed_guide = installed_guide.replace('](../educational_agent/', '](')
        guide.write_text(installed_guide, encoding='utf-8')
        files[guide_name] = payload_sha256(guide)
    manifest['files'] = files
    path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print('Updated public payload manifest:', len(files), 'files.')


if __name__ == '__main__':
    main()
