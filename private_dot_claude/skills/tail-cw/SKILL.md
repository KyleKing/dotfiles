---
name: tail-cw
description: Read AWS CloudWatch logs, metrics, alarms, and X-Ray traces from the terminal using the local tail-cw checkout instead of an installed copy. Read this BEFORE running any `aws` CLI command, and whenever a task mentions logs, log groups, tailing or searching logs, CloudWatch, Logs Insights, an alarm, or an X-Ray trace. Skip only when the logs in question are not in CloudWatch (a local file, `git log`, `docker logs`, `journalctl`, another provider).
---

# tail-cw

Prefer this over the `aws` CLI for CloudWatch.
It caches every window it fetches as
Parquet, so re-filtering and repeat questions cost nothing, and it emits NDJSON that
pipes
into `jq` or Python.

## Run it

Always from the checkout, never a `brew` or `pip` copy:

```sh
uv run --project ~/Developer/kyleking/tail-cw tail-cw <args>
```

Works from any cwd. Inside the checkout, plain `uv run tail-cw` is equivalent.
A mise-pinned shell (watch-doggo pins Python 3.12) exports `UV_PYTHON`, which beats
`requires-python`, so add `--python 3.13` there.
Pick the
account with `--profile` (`read-prod`, `read-stage`, `read-devops`), `AWS_PROFILE`, or
`[aws].profile` in config, which a preset may override for its own account.
`--demo` uses synthetic data and needs no credentials: it reaches `logs`, `tail`,
`dash`,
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
| A metric's dimension names, values  | `export dimensions --namespace WatchDoggo/App [--metric ErrorLogged]`           |
| X-Ray traces in a window            | `export xray --start 1h --expression 'service("api")'`                          |
| One trace's spans, as OTLP          | `export xray-trace <id>` (dashed, or the 32 digits a log line carries)          |
| Cache size against its limit        | `cache status`                                                                  |
| Interactive                         | `logs '<glob>' --start 2h` (`f` fields, `h` histogram, `p`/`x` pivots, `:xray`) |

A cold `export logs`, `stats`, or `summary` sends a `--filter` CloudWatch can match
exactly (text, phrases, `field:value`) as a server-side pattern and caches the result
under its own key.
A window already cached whole serves any later filter for free.
It takes globs and presets like `export summary`, and only pays for
`DescribeLogGroups` when you give it one.

On an account you have not mapped yet, run `export groups '<narrower-glob>'` first
rather than starting from a bare `'*'`.
A wildcard across every group in the account
caps at a fixed count and drops the rest, with only a `Capped at N of M matching groups`
line on stderr to say so, so a first `'*'` can quietly answer from a fraction
of what exists.

**Do not write a `jq 'fromjson'` step.** `--parsed` emits the payload the cache already
decoded, in place of the raw `message` string.
**Do not count with `jq | sort | uniq -c` or a `Counter`.** `export stats --by <field>`
does it in DuckDB against the cache, so it costs no AWS call on a window already
fetched; omit `--by` and it reports the most common fields it finds.
**Do not pipe into `head -N`.** `--limit N` stops asking CloudWatch for segments instead
of paying for the whole window first.

Every export writes `Wrote N events` to stderr when it finishes.
If you suppress stderr, you lose the only way to tell a truncated read from a complete
one: every line of a half-kept NDJSON stream parses and the last line is whole.

## Two surfaces bill, and both mislead

**Logs Insights** charges per GB scanned.
`export insights` prints a measured estimate
first and refuses above `[insights].confirm_above_gb` without `--yes`.
A `--language sql`
query names its own log groups in `FROM`, so no estimate is possible: it says so and
requires `--yes`.
A query that names its own sources (any SQL, or PPL with a `SOURCE`
clause) takes no log group arguments; PPL without one needs them, and gets an estimate.
There is no window cap: the estimate prices any window, so "when did this start" over
30 days is one query (`filter ... | stats min(@timestamp)`) behind the same ceiling.
A `| limit N` in the query decides the row count, and `--limit` overrides it.
Insights rejects a `stats ... as x` whose name a `fields ... as x` already took
(`Ephemeral field is already defined`), so give the `stats` output its own name.

**X-Ray** charges per trace *scanned*, and a filter expression does not reduce it —
`TracesProcessedCount` counts the traces it rejected.
Only a shorter window is cheaper.
`export xray` caps at 1,000 traces and prints what it spent.
An uncapped three-hour sweep
of a busy account scans ~440k traces.

Our services log a trace id as 32 bare hex digits (`6a89ad51596c…`) and X-Ray answers
only
to `1-6a89ad51-596c…`.
Same digits, dashes after the 1st and 9th.
`export xray-trace` takes either form.
The TUI's `x` pivot converts too, but refuses a worker id whose leading digits are not a
recent epoch, even though X-Ray holds those traces (see the roadmap).

Reading logs (`export logs`, `tail`, `summary`, `groups`, `alarms`) is not billed per
GB.

## Free is not the same as fast

A cold export with a filter CloudWatch can match runs server-side: a 30h phrase search
over a 12 GB group took 51 seconds.
Without one (no `--filter`, a regex, a numeric comparison, or `NOT` over a field) the
export downloads every event in the window before filtering, and stderr says so.
On a busy group that ran 26 minutes for 30 hours without finishing, printed nothing
meanwhile, and ignored Ctrl+C.
Check `export groups '<glob>'` for `stored_bytes` first.
On a multi-GB group, give an unfiltered or regex question a short window, or ask
`export insights` instead.

## Filters

`ERROR`, `"exact phrase"`, `%regex%`, `level:error`, `status:>=500`, `user.id:*`,
combined
with `AND`, `OR`, `NOT`, and parentheses (uppercase keywords; a space means `AND`).
A bare
number compares numerically; quote it for a string.
Full reference:
`docs/docs/FILTER_GUIDE.md` in the checkout.

Text matches case-sensitively, as CloudWatch does, so `error` does not find `ERROR`.
`%(?i)error%` finds any case, and runs locally.
Live tail and cold exports send the filter to AWS only when CloudWatch matches it
exactly.
Live tail refuses anything else, and an export filters it locally after the download.

## Not every failure lands here

A trigger that calls AWS from CI (a GitHub Actions step running
`aws codebuild start-build`, or any `aws` call from a pipeline) executes on the runner,
not inside a
build, so tail-cw never sees it: CloudWatch has no record of it at all.
Check `gh run view --log-failed` (or the equivalent for whatever CI system is in play)
before
assuming CloudWatch has the answer, whenever the failing call is one the trigger made
itself rather than one the running job made.

## When tail-cw cannot do it

If the task plainly wants a CloudWatch capability tail-cw lacks:

1. Answer the question now with the `aws` CLI, and say that is what you did.
1. Add or update the entry in `plans/roadmap-2026-07.md` under `## Open`, with the
    evidence: the command you had to fall back to and what it returned.
1. Only make **small** fixes in passing — a wrong flag default, a misleading message, a
    missing field on a record, a crash.
    Those come with a test and the full gates.
1. Anything larger is a separate piece of work.
    Write it in the roadmap and stop; do not
    start it inside an unrelated task.

## Working in the checkout

`./run` and nox are broken; use these directly, and all four before reporting done:

```sh
uv run ruff check --fix --unsafe-fixes && uv run ruff format
uv run pytest -q -n auto     # ~8s; drop -n auto to use --pdb
uv run mypy && uv run pyright
```

`AGENTS.local.md` carries the hard-won rules (async, Textual, cache, X-Ray).
Read it
before changing anything in `tail_cw/`.
Two that bite hardest: a binding is not covered
until a test presses the key, and a screenshot or a real terminal finds what Pilot
cannot.

## Commit your own edits

Invoking this skill is authorization to commit in this repo.
Do it rather than leaving the
tree dirty, once the four gates above are green: one commit per coherent change, the
roadmap entry included.

Conventional Commits, a single readable subject line, no body unless the "why" is
genuinely
non-obvious from it.
Write it as the user would:

```
feat(xray): read traces from X-Ray, where the span hierarchy exists
fix(query): make a field search work across groups that lack the field
docs: record what the trace scan costs
```

Do not push, and do not stage or revert changes you did not make.
`investigations/` is
untracked on purpose and belongs to another repo, so exclude it:
`git add -A ':!investigations'`.

The pre-commit hooks reformat markdown and abort the commit when they do.
That is not a
failure: re-run the same `git add` and `git commit`, and the second one lands.
