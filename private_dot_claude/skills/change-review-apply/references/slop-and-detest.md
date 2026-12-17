# slop-strata and detest, once per PR

Run each tool once per PR (once per pass in an `hq-review-merge` pass run), after the
last commit and
before the push.
In a pass-run worker, run both through `heavy.sh`.

```sh
slop-strata change --json --experimental --base "$(git merge-base origin/<base> HEAD)" \
    | jq '.result | {reading, next, removed}'
detest prove -C <project> --base origin/<base> --force --json
```

`-C` names the project the PR's code lives in (a Go module, a directory with `uv.lock`,
or a pnpm package with Vitest), never a monorepo's top.
A PR that touches several projects gets one `detest` run for each.

Reading the output:

- Each slop-strata `next` item has a `category` (`outdated-docs`, `visual-mess`,
    `sloppy-code`, `shortcut`) and a `better` line on how to write it instead.
    The list is complete and ordered: rule hits first, then functions over CC 10 the PR
    added or branched
- `removed` lists slop the PR deletes and the PR that introduced it (`introduced.pr`).
    Credit that PR in the summary rather than counting the cleanup as this PR's
- detest `proven` names the test that proves the fix; `no-proof`, `no-test`, `head-red`,
    and `loosened` are findings.
    A test that needs Docker or a database the checkout lacks is unverified, not a pass

Neither tool blocks the push.
Decide each finding and record it in the PR's AI Summary, one line each, under
`Slop and test proof`: fixed now, follow-up PR (link it), or accepted with a reason.
