"""Build self-contained agent skill directories without editing other installations."""
import argparse
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parent
SKILLS = ROOT / 'skills'
MODULES = sorted(p.name for p in SKILLS.iterdir() if (p / 'SKILL.md').is_file())


def package(name, dest):
    source = SKILLS / name
    dest.mkdir()
    shutil.copyfile(ROOT / "VERSION", dest / "VERSION")
    shutil.copyfile(ROOT / "requirements.txt", dest / "requirements.txt")
    shutil.copytree(source / 'agents', dest / 'agents')
    shutil.copytree(ROOT / 'references', dest / 'references')
    shutil.copytree(ROOT / 'scripts', dest / 'scripts',
                    ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
    (dest / 'references/modules').mkdir()
    for key in MODULES:
        content = (SKILLS / key / 'SKILL.md').read_text(encoding='utf8')
        if key == name:
            path = dest / 'SKILL.md'
            content = content.replace('../../references/', 'references/')
        else:
            path = dest / 'references/modules' / (key + '.md')
            content = content.split('---', 2)[2].lstrip().replace('../../references/', '../')
        path.write_text(content, encoding='utf8')


def install(dest, names):
    names = list(dict.fromkeys(names or MODULES))
    unknown = set(names) - set(MODULES)
    if unknown:
        raise ValueError('Unknown skills ' + ', '.join(sorted(unknown)))
    dest = dest.resolve()
    if dest == ROOT or SKILLS in (dest, *dest.parents) or ROOT / 'references' in (dest, *dest.parents) or ROOT / 'scripts' in (dest, *dest.parents):
        raise ValueError('Choose a separate installation directory')
    for name in names:
        if (dest / name).exists() or (dest / name).is_symlink():
            raise FileExistsError(f'{dest / name} exists. Choose a fresh directory for comparison.')
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest) as tmp:
        for name in names:
            package(name, Path(tmp) / name)
        for name in names:
            (Path(tmp) / name).rename(dest / name)
    return names


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dest', required=True, type=Path)
    p.add_argument('skills', nargs='*', help='Names to install. Default is the entire suite.')
    args = p.parse_args()
    try:
        for name in install(args.dest, args.skills):
            print(args.dest / name)
    except (OSError, ValueError) as error:
        p.error(str(error))
