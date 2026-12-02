#!/usr/bin/env -S uv run --script
# /// script
# dependencies = [
#   "ruamel.yaml>=0.18.16",
# ]
# ///
"""Manage mani.yaml by identifying untracked directories and sorting projects.

Usage:

```sh
# Identify untracked directories
./mani_manager.py identify

# Interactively add untracked directories (select by number: 1,3,5 or 'all')
./mani_manager.py add

# Add a specific directory name (doesn't need to exist)
./mani_manager.py add-name my-project

# Sort projects alphabetically
./mani_manager.py sort

# Compare GitHub repos (via `gh repo list`) against mani.yaml
./mani_manager.py remote [--include-archived] [--include-forks]

# Custom paths
./mani_manager.py --mani-path path/to/mani.yaml --base-path /path/to/repos identify
```

"""

from __future__ import annotations

import json
import subprocess
from argparse import ArgumentParser
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

OWNER = 'KyleKing'
IGNORED_REMOTES: frozenset[str] = frozenset({
    'dotfiles',
    'homebrew-tap',
    'not-on-pypi',
    'nvim',
    'obsidian-kyleking-vault',
    'timezone-overlap',
})


@dataclass(frozen=True)
class _Remote:
    name: str
    is_archived: bool
    is_fork: bool
    is_private: bool


def _parse_mani_yaml(mani_path: Path) -> tuple[dict[str, Any], YAML]:
    """Parse mani.yaml and return config dict and YAML instance."""
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.default_flow_style = False
    yaml.width = 4096
    yaml.indent(mapping=2, sequence=4, offset=2)

    with mani_path.open() as f:
        config = yaml.load(f)

    return config, yaml


def _get_tracked_projects(config: dict[str, Any]) -> set[str]:
    """Extract set of tracked project names from config."""
    projects = config.get('projects', {})
    return set(projects.keys()) if projects else set()


def _get_local_directories(base_path: Path) -> set[str]:
    """Get set of directory names in base_path."""
    return {
        d.name
        for d in base_path.iterdir()
        if d.is_dir() and not d.name.startswith('.')
    }


def _find_untracked_dirs(
    local_dirs: set[str],
    tracked_projects: set[str],
) -> list[str]:
    """Return sorted list of directories not tracked in mani.yaml."""
    untracked = local_dirs - tracked_projects
    return sorted(untracked)


def _prompt_project_details(dir_name: str) -> dict[str, Any]:
    """Prompt for URL and tags for a project."""
    url = input(f"  URL [git@github.com:KyleKing/{dir_name}.git]: ").strip()
    if not url:
        url = f"git@github.com:KyleKing/{dir_name}.git"

    tags_input = input('  Tags (comma-separated, optional): ').strip()

    project_config: dict[str, Any] = {'url': url}
    if tags_input:
        tags = [t.strip() for t in tags_input.split(',')]
        project_config['tags'] = tags

    return project_config


def _parse_selection(selection: str, max_index: int) -> set[int]:
    """Parse comma-separated numbers into a set of valid indices."""
    indices = set()
    parts = selection.split(',')

    for part in parts:
        part = part.strip()
        if not part:
            continue

        try:
            idx = int(part)
            if 1 <= idx <= max_index:
                indices.add(idx - 1)
        except ValueError:
            continue

    return indices


def _add_projects_interactively(
    config: dict[str, Any],
    untracked: list[str],
) -> bool:
    """Prompt to add untracked projects. Returns True if any were added."""
    if not untracked:
        print('No untracked directories found.')
        return False

    print(f"\nFound {len(untracked)} untracked directories:")
    for idx, dir_name in enumerate(untracked, 1):
        print(f"  {idx}. {dir_name}")
    print()

    selection = input("Enter numbers to add (comma-separated, or 'all'): ").strip()

    if selection.lower() == 'all':
        selected_indices = set(range(len(untracked)))
    else:
        selected_indices = _parse_selection(selection, len(untracked))

    if not selected_indices:
        print('No valid selections made.')
        return False

    if 'projects' not in config:
        config['projects'] = {}

    projects = config['projects']
    added_count = 0

    print()
    for idx in sorted(selected_indices):
        dir_name = untracked[idx]
        print(f"Configure '{dir_name}':")
        project_config = _prompt_project_details(dir_name)
        projects[dir_name] = project_config
        added_count += 1
        print()

    print(f"Added {added_count} project(s)")
    return True


def _sort_projects_alphabetically(config: dict[str, Any]) -> None:
    """Sort projects section alphabetically by key."""
    if 'projects' not in config or not config['projects']:
        return

    projects = config['projects']
    sorted_projects = dict(sorted(projects.items(), key=lambda item: item[0].lower()))
    config['projects'] = sorted_projects


def _save_mani_yaml(mani_path: Path, config: dict[str, Any], yaml: YAML) -> None:
    """Save config back to mani.yaml."""
    with mani_path.open('w') as f:
        yaml.dump(config, f)
    print(f"\nSaved to {mani_path}")


def _identify_untracked(mani_path: Path, base_path: Path) -> None:
    """Identify and display untracked directories."""
    config, _ = _parse_mani_yaml(mani_path)
    tracked = _get_tracked_projects(config)
    local_dirs = _get_local_directories(base_path)
    untracked = _find_untracked_dirs(local_dirs, tracked)

    if not untracked:
        print('No untracked directories found.')
        return

    print(f"\nFound {len(untracked)} untracked directories:")
    for dir_name in untracked:
        print(f"  - {dir_name}")


def _add_interactive(mani_path: Path, base_path: Path) -> None:
    """Interactively add untracked directories to mani.yaml."""
    config, yaml = _parse_mani_yaml(mani_path)
    tracked = _get_tracked_projects(config)
    local_dirs = _get_local_directories(base_path)
    untracked = _find_untracked_dirs(local_dirs, tracked)

    if _add_projects_interactively(config, untracked):
        _sort_projects_alphabetically(config)
        _save_mani_yaml(mani_path, config, yaml)


def _sort_projects(mani_path: Path) -> None:
    """Sort projects in mani.yaml alphabetically."""
    config, yaml = _parse_mani_yaml(mani_path)
    _sort_projects_alphabetically(config)
    _save_mani_yaml(mani_path, config, yaml)
    print('Projects sorted alphabetically.')


def _list_remotes() -> list[_Remote]:
    """List every repo owned by OWNER, including private ones."""
    result = subprocess.run(
        [
            'gh', 'repo', 'list', OWNER, '--limit', '1000',
            '--json', 'name,isArchived,isFork,isPrivate',
        ],
        capture_output=True, check=True, text=True,
    )
    return [
        _Remote(r['name'], r['isArchived'], r['isFork'], r['isPrivate'])
        for r in json.loads(result.stdout)
    ]


def _print_section(title: str, rows: list[str]) -> None:
    if rows:
        print(f"\n{title} ({len(rows)}):")
        for row in rows:
            print(f"  - {row}")


def _compare_remotes(
    mani_path: Path,
    *,
    include_archived: bool,
    include_forks: bool,
) -> None:
    """Report GitHub repos missing from mani.yaml and tracked projects missing from GitHub."""
    config, _ = _parse_mani_yaml(mani_path)
    tracked = _get_tracked_projects(config)
    remotes = {r.name: r for r in _list_remotes()}

    untracked = sorted(
        r.name
        for r in remotes.values()
        if r.name not in tracked
        and r.name not in IGNORED_REMOTES
        and (include_archived or not r.is_archived)
        and (include_forks or not r.is_fork)
    )
    _print_section(
        'On GitHub but not in mani.yaml',
        [f"{n}{' (private)' if remotes[n].is_private else ''}" for n in untracked],
    )
    _print_section(
        'In mani.yaml but missing on GitHub',
        sorted(tracked - remotes.keys()),
    )
    _print_section(
        'In mani.yaml but archived on GitHub',
        sorted(n for n in tracked & remotes.keys() if remotes[n].is_archived),
    )
    if not any([untracked, tracked - remotes.keys()]):
        print('mani.yaml matches GitHub.')


def _add_named_project(mani_path: Path, dir_name: str) -> None:
    """Add a specific directory name to mani.yaml."""
    config, yaml = _parse_mani_yaml(mani_path)

    if 'projects' not in config:
        config['projects'] = {}

    projects = config['projects']

    if dir_name in projects:
        print(f"Project '{dir_name}' already exists in mani.yaml")
        return

    url = input(f"URL [git@github.com:KyleKing/{dir_name}.git]: ").strip()
    if not url:
        url = f"git@github.com:KyleKing/{dir_name}.git"

    tags_input = input('Tags (comma-separated, optional): ').strip()

    project_config: dict[str, Any] = {'url': url}
    if tags_input:
        tags = [t.strip() for t in tags_input.split(',')]
        project_config['tags'] = tags

    projects[dir_name] = project_config
    _sort_projects_alphabetically(config)
    _save_mani_yaml(mani_path, config, yaml)
    print(f"Added '{dir_name}' and sorted projects alphabetically.")


def main() -> None:
    """Main entry point."""
    parser = ArgumentParser(description='Manage mani.yaml projects')
    parser.add_argument(
        '--mani-path',
        type=Path,
        default=Path('mani.yaml'),
        help='Path to mani.yaml file (default: mani.yaml)',
    )
    parser.add_argument(
        '--base-path',
        type=Path,
        default=Path.cwd(),
        help='Base directory to scan for projects (default: current directory)',
    )

    subparsers = parser.add_subparsers(dest='command', required=True)

    subparsers.add_parser(
        'identify',
        help='Identify untracked directories',
    )

    subparsers.add_parser(
        'add',
        help='Interactively add untracked directories',
    )

    add_name_parser = subparsers.add_parser(
        'add-name',
        help='Add a specific directory name to mani.yaml',
    )
    add_name_parser.add_argument(
        'dir_name',
        type=str,
        help='Directory name to add',
    )

    remote_parser = subparsers.add_parser(
        'remote',
        help='Compare GitHub repos (gh repo list) against mani.yaml',
    )
    remote_parser.add_argument(
        '--include-archived',
        action='store_true',
        help='Report archived repos that are not tracked',
    )
    remote_parser.add_argument(
        '--include-forks',
        action='store_true',
        help='Report forks that are not tracked',
    )

    subparsers.add_parser(
        'sort',
        help='Sort projects alphabetically',
    )

    args = parser.parse_args()

    match args.command:
        case 'identify':
            _identify_untracked(args.mani_path, args.base_path)
        case 'add':
            _add_interactive(args.mani_path, args.base_path)
        case 'add-name':
            _add_named_project(args.mani_path, args.dir_name)
        case 'remote':
            _compare_remotes(
                args.mani_path,
                include_archived=args.include_archived,
                include_forks=args.include_forks,
            )
        case 'sort':
            _sort_projects(args.mani_path)


if __name__ == '__main__':
    main()
