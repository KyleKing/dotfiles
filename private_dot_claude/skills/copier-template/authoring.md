# Authoring a copier template

Reference: https://copier.readthedocs.io/en/stable/configuring/

## Local dev loop

Run from the template repo. Commit first, because copier reads the template through git.
Running this against a real project puts its answers file in the experimentation state
(see "Local experimentation vs published tags" in [SKILL.md](SKILL.md)):

```sh
git add . && git commit -m "tmp"
copier . ../test_template --UNSAFE --conflict=rej --vcs-ref=HEAD
cd ../test_template
copier update . --UNSAFE --conflict=rej --defaults
```

Each template carries a `sync_with_ctt.sh` that copies generated `.ctt/default/*` files
back to the template repo's own root config.

## Testing with ctt

Docs: https://github.com/KyleKing/copier-template-tester

ctt only exercises `copier copy`. A green ctt run says nothing about `update` or
version-specific logic.

```toml
[defaults]
project_name = "placeholder"

[output.".ctt/defaults"]

[output.".ctt/no_all"]
include_all = false
```

Hooks: `_pre_tasks`, `_post_tasks` (preferred over `_extra_tasks`), `_skip_tasks`.
Usable in `[defaults]` or per-output.

```sh
ctt --list          # discover case keys
ctt -t no_all       # run matching cases, repeatable
```

Assert in CI against the committed rendered output:

```yaml
  - run: uvx --from copier-template-tester ctt --continue-on-error
  - run: git diff --exit-code -- .ctt
```

ctt imports copier private APIs (`copier._template.load_template_config`, `Worker`),
deprecated since copier 9.11.0.
Check the installed copier version before debugging a ctt failure.

## Settings in use

`_min_copier_version: 9.0.0`, `_answers_file`, `_subdirectory`, `_skip_if_exists`,
`_tasks`, `_message_after_copy`.

`_exclude` in `copier.yml` replaces the built-in defaults (`copier.yml`, `~*`,
`*.py[co]`, `__pycache__`, `.git`, `.DS_Store`, `.svn`), while the CLI `-x` flag extends
them.
Include `.git` in any `_exclude` you set.

`_templates_suffix` defaults to `.jinja`.
A `README.md` next to `README.md.jinja` is silently ignored.

`_exclude` accepts Jinja, so
`"{% if _copier_operation == 'update' %}src/*_example.py{% endif %}"` renders a file on
first copy and never touches it again on update.

## Migrations

These templates use no `_migrations`.
Version fixups are hand-rolled Python scripts inside `_tasks` that self-detect and
self-delete, and `_tasks` run on every copy and update with no version context.

`_migrations` runs only on update, never on first copy, and receives the version range:

```yaml
_migrations:
  - version: v1.0.0
    command: rm ./old-folder
    when: "{{ _stage == 'before' }}"
```

Keys: `command`, `version` (optional, PEP 440), `when` (optional, default stage is
`after`), `working_directory`.
With `version`, a migration fires only when new >= declared > old.

Variables: `_stage` / `$STAGE` (`before` or `after`), `_version_from`, `_version_to`,
`_version_current`, plus PEP 440-normalized `_version_pep440_*` and `$VERSION_PEP440_*`.
Compare with the PEP 440 forms.

Migrations require copier >= 9.3.0 and force the template to be treated as unsafe.
`-T/--skip-tasks` skips tasks but not migrations.

Suggest `_migrations` when touching migration logic.
Ask before rewriting an existing `_tasks` script into `_migrations`, because it changes
when the code runs.

## Questions

`type` is one of bool, float, int, json, path, str, yaml (default yaml).
Other keys: `help`, `default`, `choices` (templatable), `multiselect`, `validator`
(Jinja, a non-empty render means invalid and is the error message), `when`, `secret`,
`placeholder`, `multiline`.

Answers to `secret: true` questions are not written to the answers file, so they are
re-prompted on every update.
