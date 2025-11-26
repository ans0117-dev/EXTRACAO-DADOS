#!/usr/bin/env python3
"""bump_version.py

Sincroniza a versão entre `pyproject.toml` e `VERSION` e atualiza `CHANGELOG.md`.

Uso:
  - Para setar uma nova versão em ambos os arquivos e mover o conteúdo de 'Unreleased' para a nova versão:
      python scripts/bump_version.py --set 0.2.0

  - Para sincronizar `pyproject.toml` -> `VERSION`:
      python scripts/bump_version.py --from-pyproject

  - Para sincronizar `VERSION` -> `pyproject.toml`:
      python scripts/bump_version.py --from-file

Faz backup dos arquivos alterados adicionando sufixo `.bak`.
"""
from __future__ import annotations

import argparse
import datetime
import re
from pathlib import Path
from typing import Optional


ROOT = Path(__file__).resolve().parents[1]
PYPROJECT = ROOT / 'pyproject.toml'
VERSION_FILE = ROOT / 'VERSION'
CHANGELOG = ROOT / 'CHANGELOG.md'


def read_text(p: Path) -> str:
    return p.read_text(encoding='utf-8') if p.exists() else ''


def write_text(p: Path, text: str, backup: bool = True) -> None:
    if backup and p.exists():
        p.with_suffix(p.suffix + '.bak').write_text(p.read_text(encoding='utf-8'), encoding='utf-8')
    p.write_text(text, encoding='utf-8')


def get_version_from_pyproject(text: str) -> Optional[str]:
    # localiza a seção [project] e procura a primeira ocorrência "version = "..." dentro dela
    m = re.search(r"(?ms)^\[project\].*?$(.*?)^(?:\[|$)", text)
    if m:
        sec = m.group(0)
        vm = re.search(r'version\s*=\s*"([^"]+)"', sec)
        if vm:
            return vm.group(1)
    # fallback: procurar primeira ocorrência global
    vm = re.search(r'version\s*=\s*"([^"]+)"', text)
    return vm.group(1) if vm else None


def set_version_in_pyproject(text: str, new_version: str) -> str:
    # tenta trocar apenas dentro da seção [project]
    def _replacer(m):
        sec = m.group(0)
        sec2, n = re.subn(r'(version\s*=\s*)"[^"]+"', r"\1\"%s\"" % new_version, sec, count=1)
        return sec2

    new_text, nsub = re.subn(r'(?ms)^\[project\].*?^(?=\[|$)', _replacer, text)
    if nsub:
        return new_text
    # fallback: global replace first occurrence
    new_text, n = re.subn(r'(version\s*=\s*)"[^"]+"', r'\1"%s"' % new_version, text, count=1)
    return new_text


def update_changelog(changelog_text: str, new_version: str, date_str: str) -> str:
    # Encontra o bloco Unreleased e o seguinte header de versão
    unre_head = re.search(r"(?m)^## \[Unreleased\].*?^(?=## \[|\Z)", changelog_text)
    if not unre_head:
        # não encontrou Unreleased, apenas adiciona nova seção no topo
        insert = f"\n## [{new_version}] - {date_str}\n\n- No changes recorded.\n\n"
        return changelog_text + insert

    unre_block = unre_head.group(0)
    # conteúdo entre Unreleased e próximo header
    # remove o cabeçalho '## [Unreleased]' e pega o conteúdo em si
    content = re.sub(r"(?m)^## \[Unreleased\]\s*", '', unre_block).strip()

    if not content or re.search(r'No changes yet|No changes recorded', content, re.I):
        moved = '- No changes recorded.'
    else:
        moved = content

    # limpa o bloco Unreleased (deixa o header e uma linha em branco)
    new_unreleased = '## [Unreleased]\n\n'

    # constrói nova seção para a versão
    new_section = f"## [{new_version}] - {date_str}\n\n{moved}\n\n"

    # substitui o bloco Unreleased pelo header limpo + nova section + restante do changelog
    start = unre_head.start()
    end = unre_head.end()
    new_text = changelog_text[:start] + new_unreleased + new_section + changelog_text[end:]
    return new_text


def main():
    parser = argparse.ArgumentParser(description='Bump/sync project version files')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--set', help='Set new version (e.g. 0.2.0) and update files')
    group.add_argument('--from-pyproject', action='store_true', help='Sync VERSION from pyproject.toml')
    group.add_argument('--from-file', action='store_true', help='Sync pyproject.toml from VERSION file')
    parser.add_argument('--no-backup', action='store_true', help='Do not create .bak backups')
    args = parser.parse_args()

    py_text = read_text(PYPROJECT)
    file_text = read_text(VERSION_FILE).strip()
    changelog_text = read_text(CHANGELOG)

    backup = not args.no_backup

    if args.set:
        new_version = args.set
        # update pyproject
        new_py = set_version_in_pyproject(py_text, new_version)
        write_text(PYPROJECT, new_py, backup=backup)
        # update VERSION file
        write_text(VERSION_FILE, new_version + '\n', backup=backup)
        # update changelog
        date_str = datetime.date.today().isoformat()
        new_ch = update_changelog(changelog_text, new_version, date_str)
        write_text(CHANGELOG, new_ch, backup=backup)
        print(f'Updated pyproject.toml, VERSION and CHANGELOG to {new_version}')
        return

    if args.from_pyproject:
        v = get_version_from_pyproject(py_text)
        if not v:
            print('Could not read version from pyproject.toml')
            return
        write_text(VERSION_FILE, v + '\n', backup=backup)
        print(f'Synced VERSION <- pyproject.toml ({v})')
        return

    if args.from_file:
        if not file_text:
            print('VERSION file is empty')
            return
        new_py = set_version_in_pyproject(py_text, file_text)
        write_text(PYPROJECT, new_py, backup=backup)
        print(f'Synced pyproject.toml <- VERSION ({file_text})')
        return

    parser.print_help()


if __name__ == '__main__':
    main()
