# hk.pkl reference

Read this for broader changes: debugging a step that will not run, migrating hand-rolled
steps to builtins, restructuring hooks, or writing a config from scratch.
The audit procedure and the two highest-frequency rules are in [SKILL.md](SKILL.md).

## Debugging and validating a config

Ask hk what it would do before running steps:

```sh
hk check --plan
hk check --why              # --plan plus the skip/include reason per step
hk check --why <step>       # focus on one step
hk check --plan --json      # machine-readable plan
```

Neither flag executes a step.
Reasons include `filter_no_match`, `disabled via HK_SKIP_STEPS`, and a failed
`condition`.
Use these instead of temporary `echo` debugging in a step.

### Timing and tracing

- `--trace` (or `HK_TRACE=1` / `HK_TRACE=text`) prints a span tree with per-step timing
- `HK_TRACE=json` (or `--trace --json`) emits newline-delimited JSON spans
- `HK_TIMING_JSON=/path/to/file.json` writes a summary report (total wall time, per-step
    wall time, profiles each step ran under)
- `HK_LOG=debug` / `HK_LOG=trace` (or `-v` / `-vv`) set log verbosity.
    `HK_LOG_FILE` / `HK_LOG_FILE_LEVEL` redirect and re-level the log file at
    `~/.local/state/hk/hk.log`

Use `--plan`/`--why` when a step does not run or skip as expected, and
`--trace`/`HK_TIMING_JSON` when steps run slowly.

## Version pinning in detail

`amends` and `import` must be the first members of the module and cannot interpolate.
Hoisting a `local hk_version` above them is a hard evaluation error
(`Keyword 'amends' is not allowed here`) and hk fails to load the config:

```pkl
// WRONG
local hk_version = "1.53.0"
amends "package://github.com/jdx/hk/releases/download/v\(hk_version)/hk@\(hk_version)#/Config.pkl"
```

Repeat the literal and keep `min_hk_version` equal to it:

```pkl
amends "package://github.com/jdx/hk/releases/download/v1.53.0/hk@1.53.0#/Config.pkl"
import "package://github.com/jdx/hk/releases/download/v1.53.0/hk@1.53.0#/Builtins.pkl"

min_hk_version = "1.53.0"
```

On upgrade, change all three together.

## Staging in detail

Since 1.33.0, a step with a `fix` command and no `stage` key defaults to
`stage = "<JOB_FILES>"`, so write nothing:

```pkl
["trailing-whitespace"] = Builtins.trailing_whitespace   // fixes are staged
```

Fix during an audit:

- Pinned below 1.33.0 with fix-only steps and no `stage`: fixes stay in the working tree
    and the commit records unfixed content.
    Upgrade the pin
- Pinned at or above 1.33.0 with an explicit `stage` glob: drop the key, because
    `stage = List("**/*.py")` stages unrelated files the step never touched

Keep an explicit `stage` only when a fix writes files it was not given:

```pkl
["regenerate-types"] {
  glob = List("api/schema/**/*.py")
  check = null
  fix = "make gentypes"
  stage = List("dashboard/src/common/v1.ts")   // outputs, not job files
}
```

Hook-level `stage: Boolean` (default `true`) is the master switch, and `stage` in
`hk.pkl` overrides it.
A `stage` without a `fix` is a validation error.

## Prefer builtins over hand-rolled shell steps

Builtins carry a `check_diff`, so `check_first` (default `true`) skips the write when a
file is already clean.
Hand-rolled fix-only steps cannot, so do not work around them with
`check_first = false`.

Migrate `pre-commit-hooks` shell-outs to their builtin:

| Hand-rolled step            | Builtin                               |
| --------------------------- | ------------------------------------- |
| `check-added-large-files`   | `Builtins.check_added_large_files`    |
| `check-merge-conflict`      | `Builtins.check_merge_conflict`       |
| `check-symlinks`            | `Builtins.check_symlinks`             |
| `check-yaml`                | `Builtins.yamllint`                   |
| `end-of-file-fixer`         | `Builtins.newlines`                   |
| `mixed-line-ending`         | `Builtins.mixed_line_ending`          |
| `trailing-whitespace-fixer` | `Builtins.trailing_whitespace`        |
| `toml-sort`                 | `Builtins.taplo` or `Builtins.tombi`  |
| `pkl eval ... >/dev/null`   | `Builtins.pkl`, `Builtins.pkl_format` |
| detect private keys         | `Builtins.detect_private_key`         |

Check `hk builtins` (140+) before writing a step by hand.
Override with parenthesized amend instead of copying the definition:

```pkl
["shellcheck"] = (Builtins.shellcheck) {
  check = "shellcheck --severity=warning {{ files }}"
}
["mixed-line-ending"] = (Builtins.mixed_line_ending) { exclude = List("tests/**") }
```

When a builtin resolves the wrong binary (global `ruff` instead of the project's pinned
one), override the command or set `prefix = "mise exec --"` / `"uv run"`.

## Define steps once, spread into hooks

Bind step mappings to `local` values and spread them.
Default to this four-hook shape (`check` and `fix` back `hk check` / `hk fix`):

```pkl
local linters = new Mapping<String, Step> { /* ... */ }
local slow_checks = new Mapping<String, Step> { /* tests, typecheck */ }

hooks {
  ["pre-commit"] {
    fix = true
    stash = "git"
    steps = linters
  }
  ["pre-push"] { steps = new { ...slow_checks; ...linters } }
  ["commit-msg"] { steps = commit_msg_checks }
  ["fix"]   { fix = true; steps = linters }
  ["check"] { steps = new { ...slow_checks; ...linters } }
}
```

For repeated step shapes across directories use a function.
For shared `dir`, `prefix`, `shell`, or `exclude`, use a `Group`, which children
inherit:

```pkl
local function ruffStep(project: String) = new Step {
  glob = "**/*.py"     // matched relative to `dir`, not repo root
  dir = project
  batch = true
  check = "uv run --project \(project) ruff check {{files}}"
  fix = "uv run --project \(project) ruff check --fix {{files}}"
}

local services = List("api", "common", "workers")
local python = new Mapping<String, Step> {
  for (s in services) { ["ruff:\(s)"] = ruffStep(s) }
}
```

Keep step keys alphabetical within a mapping.

## Other settings

- `stash = "git"` on `pre-commit` when `fix = true`.
    `"patch-file"` preserves untracked files.
    Never use `"none"` (the default) for a fixing hook
- `types = List("text")` instead of a hand-maintained extension glob for whitespace and
    newline checks
- `exclude` at config level for generated or vendored trees
- `batch = true` for per-file tools, `batch = false` for whole-project commands
    (`tsc --noEmit`, `pyright`)
- `depends` to order a formatter after its linter, or any step after a dependency-sync
    step
- `check = null` marks a step fix-only, and hk skips it in check mode
- Put slow whole-suite steps on `pre-push`, not `pre-commit`

## Merge commits

A merge that `git merge` commits on its own runs only `pre-merge-commit`, never
`pre-commit`.
A conflicted merge finished with `git commit` is an ordinary commit and runs
`pre-commit`.
Without a `pre-merge-commit` hook, a clean auto-merge skips every fixer.

Declare the hook with `fail_on_fix = true`, because a fix staged by the hook never
reaches that merge commit.
Failing stops the merge with the fix staged, and `git commit --no-edit` finishes it and
runs `pre-commit` on the fixed tree:

```pkl
["pre-merge-commit"] {
  fix = true
  fail_on_fix = true
  steps = linters
}
```

Run `hk install` again after adding it.

## Skip a hook for one command

Scope `HK_SKIP_HOOK` to the invocation.
Name `pre-merge-commit` for a clean auto-merge, and `pre-commit` for a conflicted merge
finished with `git commit`:

```sh
HK_SKIP_HOOK=pre-merge-commit git merge --no-ff feature-branch
```

`skip_hooks` (`HK_SKIP_HOOK` / `HK_SKIP_HOOKS`, git config `hk.skipHook`, or
`skip_hooks` in `.hkrc.pkl`) skips the whole hook.
To skip one step, use `skip_steps` / `HK_SKIP_STEPS`.

## Writing a new config

Start from the current release, builtins only, four hooks, no `stage` keys.
Add project-specific steps after `hk check --all` passes on the base.

Install with `hk install --mise` so hooks resolve mise-managed tools.
Mention the escape hatches `HK=0` and `git ... --no-verify` in a header comment.
