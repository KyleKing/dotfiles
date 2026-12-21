---
name: tail-cw
description: Read AWS CloudWatch logs, metrics, alarms, and X-Ray traces from the terminal using the local tail-cw checkout. Read this BEFORE running any `aws` CLI command, and whenever a task mentions logs, log groups, tailing or searching logs, CloudWatch, Logs Insights, an alarm, or an X-Ray trace. Skip when the logs are not in CloudWatch (a local file, `git log`, `docker logs`, `journalctl`, another provider).
---

# tail-cw

Prefer this over the `aws` CLI for CloudWatch.
It caches every fetched window as Parquet and emits NDJSON that pipes into `jq` or
Python.

## Run it

Always from the checkout, never a `brew` or `pip` copy:

```sh
uv run --project ~/Developer/kyleking/tail-cw tail-cw <args>
```

This works from any cwd. Inside the checkout, plain `uv run tail-cw` is equivalent.
A mise-pinned shell that exports `UV_PYTHON` (for example Python 3.12) needs
`--python 3.13`.
Pick the account with `--profile` (`read-prod`, `read-stage`, `read-devops`),
`AWS_PROFILE`, or `[aws].profile` in config, which a preset may override for its own
account.
`--demo` uses synthetic data, needs no credentials, and reaches `logs`, `tail`, `dash`,
the group browser, and `export logs`, `stats`, and `summary`.

## Command map

| Need                                | Command                                                                         |
| ----------------------------------- | ------------------------------------------------------------------------------- |
| Events for a window, as NDJSON      | `export logs '<glob>' --start 2h [--filter '<expr>']`                           |
| The decoded payload, not the line   | `export logs '<glob>' --parsed`                                                 |
| A sample without paying for it all  | `export logs '<glob>' --limit 50`                                               |
| How many of each value              | `export stats '<glob>' --by level --by parsed.http.status`                      |
| Live tail                           | `export tail <group> [--filter '<expr>']`                                       |
| Which groups exist, with metadata   | `export groups '<glob>'`                                                        |
| Rank recurring errors and warnings  | `export summary '<glob>' --start 1h`                                            |
| A real query (billed)               | `export insights '<glob>' --query '...' [--language sql\|ppl]`                  |
| Rank alarms by flapping             | `export alarms [<prefix>] --counts --start 7d`                                  |
| One alarm's transitions, datapoints | `export alarms <name> --history --start 7d`                                     |
| Where an alarm notifies             | `export alarms <prefix>` (`alarm_actions`, `ok_actions`, `alarm_rule`)          |
| Metric datapoints                   | `export metrics --namespace AWS/ECS --metric CPUUtilization`                    |
| A metric's dimension names, values  | `export dimensions --namespace <Namespace> [--metric ErrorLogged]`              |
| X-Ray traces in a window            | `export xray --start 1h --expression 'service("api")'`                          |
| One trace's spans, as OTLP          | `export xray-trace <id>` (dashed, or the 32 digits a log line carries)          |
| Cache size against its limit        | `cache status`                                                                  |
| Interactive                         | `logs '<glob>' --start 2h` (`f` fields, `h` histogram, `p`/`x` pivots, `:xray`) |

`export logs`, `stats`, and `summary` take globs and presets, and send a `--filter`
CloudWatch can match exactly (text, phrases, `field:value`) as a server-side pattern.
A window already cached whole serves any later filter for free.

On an unmapped account, run `export groups '<narrower-glob>'` first, never a bare `'*'`.
A wildcard across the account caps at a fixed count and drops the rest, with only a
`Capped at N of M matching groups` line on stderr.

- Do not write a `jq 'fromjson'` step. `--parsed` emits the decoded payload in place of
    the raw `message`
- Do not count with `jq | sort | uniq -c` or a `Counter`.
    `export stats --by <field>` counts from the cache with no AWS call on a fetched window.
    Omit `--by` for the most common fields
- Do not pipe into `head -N`. Use `--limit N`, which stops asking CloudWatch for segments

Every export writes `Wrote N events` to stderr when it finishes.
Never suppress stderr, because it is the only way to tell a truncated read from a
complete one.

## Two surfaces bill

Logs Insights charges per GB scanned.
`export insights` prints a measured estimate first and refuses above
`[insights].confirm_above_gb` without `--yes`.
A `--language sql` query names its own log groups in `FROM`, gets no estimate, and
requires `--yes`.
A query that names its own sources (any SQL, or PPL with a `SOURCE` clause) takes no log
group arguments.
PPL without one needs them and gets an estimate.
There is no window cap, so "when did this start" over 30 days is one query
(`filter ... | stats min(@timestamp)`) behind the same ceiling.
A `| limit N` in the query sets the row count, and `--limit` overrides it.
Give a `stats` output a name no `fields ... as x` already took
(`Ephemeral field is already defined`).

X-Ray charges per trace scanned, and a filter expression does not reduce it.
Only a shorter window is cheaper.
`export xray` caps at 1,000 traces and prints what it spent.

Services log a trace id as 32 bare hex digits (`6a89ad51596c…`) and X-Ray takes
`1-6a89ad51-596c…` (dashes after the 1st and 9th digit).
`export xray-trace` takes either form.
The TUI's `x` pivot converts too, but refuses a worker id whose leading digits are not a
recent epoch (see the roadmap).

Reading logs (`export logs`, `tail`, `summary`, `groups`, `alarms`) is not billed per
GB.

## Free is not the same as fast

A cold export with a filter CloudWatch can match runs server-side.
Without one (no `--filter`, a regex, a numeric comparison, or `NOT` over a field) the
export downloads every event in the window before filtering, and stderr says so.
On a busy group this can run for many minutes with no output and ignore Ctrl+C.
Check `export groups '<glob>'` for `stored_bytes` first.
On a multi-GB group, give an unfiltered or regex question a short window, or use
`export insights`.

## Filters

`ERROR`, `"exact phrase"`, `%regex%`, `level:error`, `status:>=500`, `user.id:*`,
combined with `AND`, `OR`, `NOT`, and parentheses (uppercase keywords, a space means
`AND`).
A bare number compares numerically, and a quoted one compares as a string.
Full reference: `docs/docs/FILTER_GUIDE.md` in the checkout.

Text matches case-sensitively, so `error` does not find `ERROR`.
`%(?i)error%` finds any case and runs locally.
Live tail and cold exports send the filter to AWS only when CloudWatch matches it
exactly.
Live tail refuses anything else, and an export filters it locally after the download.

## Not every failure lands here

A trigger that calls AWS from CI (a GitHub Actions step running
`aws codebuild start-build`, or any `aws` call from a pipeline) runs on the runner, so
CloudWatch has no record of it.
When the failing call is one the trigger made itself, check `gh run view --log-failed`
(or the CI system's equivalent) first.

## When tail-cw cannot do it

If the task needs a CloudWatch capability tail-cw lacks:

1. Answer with the `aws` CLI and say that is what you did
1. Add or update the entry in `plans/roadmap-2026-07.md` under `## Open`, with the fallback
    command and what it returned
1. Make only small fixes in passing (a wrong flag default, a misleading message, a missing
    field on a record, a crash), each with a test and the full gates
1. Write anything larger in the roadmap and stop.
    Do not start it inside an unrelated task

## Working in the checkout

`./run` and nox are broken. Run all four before reporting done:

```sh
uv run ruff check --fix --unsafe-fixes && uv run ruff format
uv run pytest -q -n auto     # drop -n auto to use --pdb
uv run mypy && uv run pyright
```

Read `AGENTS.local.md` (async, Textual, cache, X-Ray rules) before changing anything in
`tail_cw/`.
A binding is not covered until a test presses the key, and a screenshot or real terminal
finds what Pilot cannot.

## Commit your own edits

Invoking this skill authorizes commits in this repo.
Once the four gates are green, commit instead of leaving the tree dirty: one commit per
coherent change, the roadmap entry included.

Use Conventional Commits, a single readable subject line, and no body unless the "why"
is non-obvious.
Write it as the user would:

```
feat(xray): read traces from X-Ray, where the span hierarchy exists
fix(query): make a field search work across groups that lack the field
docs: record what the trace scan costs
```

Do not push, and do not stage or revert changes you did not make.
Exclude the untracked `investigations/` directory: `git add -A ':!investigations'`.

The pre-commit hooks reformat markdown and abort the commit when they do.
Re-run the same `git add` and `git commit`, and the second one lands.
