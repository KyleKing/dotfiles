---
name: change-review
description: Write pull request review comments and replies to review threads in the user's voice, staged through the second-look CLI. Use when reviewing a PR or diff and producing comments, when replying to a bot thread (CodeRabbit, Codex), when triaging or applying review findings, or when preparing a review for the user to proofread before posting.
---

# Change review

How to write review comments the user will actually post.
The `second-look` skill owns the mechanics (commands, batch shape, what posts, what is
refused) and is generated from the binary, so read it before the first batch instead of
working from memory, and refresh it after an upgrade:

```sh
second-look skill > ~/.claude/skills/second-look/SKILL.md
```

This file is the half the binary cannot know: what to read, what to run, what to say,
and
in whose voice.
The CLAUDE.md prose rules apply.
Check drafts against `writing-voice`'s `voice-examples.md`, because short comments are
where its tics slip through (spatial verbs like "land" for plain facts, "too" with
nothing
named, a question with no proposed answer).

Related skills: `change-review-apply` actions a review someone left, and also sweeps
merged PRs for reviews nobody actioned.

## Queue and stacks

```sh
second-look inbox --json | jq -r '.[] | select(.bucket=="to review")
  | .items[]? | select(.draft==false) | "\(.repository)#\(.number)"'
```

The inbox holds only what requests the user's review.
For "review X's open PRs", list by
author and skip the inbox:

```sh
gh pr list --state open --author <login> --json number,title,isDraft,baseRefName,headRefName
```

Check out in the repo's review checkout when it has one (irm: `irm-1-review`), never one
reserved for the user's manual work.

Skip drafts. Parallelize across two or three full checkouts at most, one review each,
never a worktree, and leave a dirty tree alone because it is somebody's parked work.

`~/.config/my_config/ai-pr-stack.py <pr>` prints the stack bottom first.
`second-look get` every level and read them bottom up, since an upper diff excludes the
lower ones.
Stage each finding on the PR that introduces the code, once.
A cause that spans the stack
gets one comment on the lowest PR and none above it, unless the upper PR widens who can
reach it.
Then one short comment names the new reach and points at the lower one.

## Before writing anything

Gather what the diff cannot show, for every level of the stack:

- The child ticket holding the real spec (walk down from the epic) and each acceptance
    criterion against the code
- The PR description, test plan, and rollout or manual steps, which are part of the
    change.
    Check any step that asks a person to run something in production against the repo's
    own mechanism for that kind of step
- The customer thread behind a support ticket, where scope and competing diagnoses get
    lost in Linear's one-line summary
- Whether a bot reviewed at all, since a non-default base, exhausted credits, or an
    unlinked account looks identical to a clean review.
    Say which in the review
- For an alarm, scheduled job, or monitor: what triggers it, which ref and target it runs
    against, and how far that lags.
    Trace each fallback to its end state
- Any gate or flag with a removal condition that already holds

Confirm every anchor outside the diff against the checked-out code, because bot and
subagent findings cite lines that do not exist.
`line` is post-image on `RIGHT`, pre-image on `LEFT`.

## Challenge the premise

A correct implementation of the wrong change still gets a bad review.
Before reading line by line, state the problem in your own words from the ticket or
thread, then try to break the case for this change.
Scale this to risk: a small, reversible fix needs only the first two questions, while
schema, auth, data, infra, public API, or new-dependency changes need all of them, plus
how the change fails and how it rolls back.

- Is the problem real and still happening?
    Look for the log, query, reproduction, or customer message behind it
- Is the stated cause proven?
    A fix built on a plausible diagnosis may only hide the symptom
- Which assumptions must hold (data shape, volume, ordering, who calls it, what users
    do)?
    Check the riskiest against code or data
- Does it need to exist? Compare it with doing nothing, deleting code, configuration,
    or a mechanism the repo or a dependency already has
- Is it solved in the right layer, once, or will the next caller need the same patch?
- Does the scope match the problem?
    Name what the ticket asks for that is missing, and what ships that nobody asked for
- What does merging commit us to (schema, API, stored data, a new service, an operating
    chore), and how hard is it to undo?

A concern here goes in the review body, ahead of any inline finding, because it can make
those moot.
State the assumption, the evidence against it or the evidence missing, and the
alternative with its tradeoff.
When only the author can settle it, ask, with your proposed answer.

## What a good review gives

The author should learn first whether the approach holds, then what must change before
merge, then what is optional.

- The body is posted only to push back on the premise, to state a condition on an
    approval, or to report an HQ gap.
    When the approach holds, leave `body` empty and put what you challenged in
    the `note`, which stays local.
    The median posted body across 44 reviews is 8 words
- A recurring problem is one comment that names the pattern and where else it occurs
- Few comments that change what merges beat full coverage, so drop nits that would bury
    them
- Separate blockers from preferences, and follow-ups from this PR
- When the premise and design hold, say what you challenged and what settled it in the
    review `note`

## Your own pass comes first

Read every source file in the diff yourself before opening a bot thread, and stage what
you find as top-level comments.
A review made only of replies to bots gives the user nothing to post beyond "LGTM".
Bots catch line-level mechanism bugs well, so look hardest at what they miss: one rule
decided in two places, an argument whose meaning shifts or that is silently ignored,
churn the change did not need, a skipped iteration that still consumes shared state,
comments and docs that break the repo's rules, and tests that restate a neighbor.
Ask whether an item belongs at all before correcting its fields.

In a batch, a subagent per PR told to ignore the bot threads works well.
Verify any premise you hand it, and give its findings the same attack pass as a bot's.
When your pass finds nothing, list what you checked in the review `note`.

## Every finding is a claim to break

Treat bot, subagent, and your own findings alike: try to refute each one first (the
caller that never passes the bad value, the guard upstream, the lock already held, the
helper that already caches).
Judge mechanism, severity, and fix separately, at the current head.
Record the verdict in the comment's `note`: `refuted`, `real but overstated`,
`real, fix wrong`, `confirmed by reading`, or `confirmed by running`.
Only `confirmed by running` supports a blocker or major on a behavior claim, and an
all-confirmed tally means re-arguing the weakest one.

Worth keeping even though they get dropped by default: a preserved bad behavior the
ticket asked to fix (say it predates the PR), a constraint met only by a library
default, and a question the code cannot settle (propose the experiment).

## Review a gate by its siblings

A new permission, scope, or entry check protects only the path it sits on.
List every sibling
path that reaches the same tools or data (other playbooks, channels, routes, workers)
and read
each tool the gate does not cover for its own check.
Stage the finding on the PR that adds the
gate, and name the experiment that would prove it.

## Improve HQ while reviewing by hand

Read HQ's threads on the PR before your own pass (`second-look show <pr> --threads`) and
say in
the review `note` whether it reviewed the current head.
After the pass, list what you found that
HQ did not and any HQ finding you refuted, each with the diff line and what would have
caught
it (a repo rule, a skill gap, a file it never read).
Check what HQ's test plan exercised, since a pass can mean it only saw an empty page.
When HQ missed something that matters, say so in one or two sentences of the review
`body`, mention the PR author, and leave the follow-up to them instead of filing a
ticket.
Fold recurring misses into the repo's `code-review` skill.

## Before staging

Cut or fix each draft that fails one of these.
Each showed up in the user's edits and
skips on the PR 21891 and 21897 reviews, and the first three also in 33 skipped agent
drafts across 44 posted reviews:

- Duplicates of the same cause on another PR or in another comment on this one
- A question the code can answer. Read the sibling (Ask, the other route, the caller) and
    state the result, or drop it
- A reply on a bot thread that only confirms the bot.
    It is a `skip` before it is staged
- A menu of designs. Give one ask and the cost of the other path in a clause
- A test-gap nit for a branch you have not shown is reachable
- Length over about 45 words. Posted comments have a median of 39 words and one
    observation each, with "I think" on the claim

A confirmed-by-running finding was still skipped when it only agreed with an open
thread,
so run results earn a place by changing what merges, not by being run.

## Escape audit

When asked how past reviews fared, or after a reviewed PR merges, run
`python3 -I ~/.claude/skills/change-review/escapes.py [PR ...]` in a checkout.
It lists
later `fix` and `revert` commits that share two or more source files with a reviewed PR.
Each hit is a lead: read the fix and say whether the review, or HQ, could have caught
it.
Record misses in the review `note` and on the HQ ticket.

## Judge the tests

For each new or changed test, ask whether it would fail if the behavior broke, reading
its inputs and assertions.
Name the riskiest path no test reaches, and ask for a test only where one meets the
CLAUDE.md bar.

## Run the checkers

On a checked-out head, run what applies and keep the output in the review `note`.
Each result is a lead to verify, and its numbers are never posted.

- `slop-strata change --rev HEAD --base "$(git merge-base origin/<base> HEAD)"` shows
    where complexity grew
- Where the repo has `.detest/`, `detest context <changed paths>` lists the rules and
    past harms for those paths
- On a fix PR in such a repo, `detest prove --base origin/<base>` shows whether a changed
    test fails without the fix.
    Its short-lived worktrees are an allowed exception to the no-worktree rule

## Run behavior claims

A claim about behavior gets executed, using the cheapest thing that prints the answer:
one
targeted test file (never the whole suite),
a scratch script, or the running app.
Put the command and its output in the `note`, and when running was impossible, say why.
A red CI check is evidence only after you read its log
(`gh-lazydispatch export diagnose <run-id>`).

Tricks that work: subclass the PR's test class in a scratch file to reuse its
fixtures, reproduce a race by patching an awaited call between two phases to do the
competing write, and run a flaky file several times with `--retry=0`, then the test
alone.
Keep evidence outside the checkout, because `second-look get` refuses untracked files.
On macOS, a dead `make test-*` run can leave Postgres servers holding SysV shared
memory:
stop only `postgres -D` processes with parent PID 1 whose pytest is gone, never a
`.pgdata` dev database.

## Exercise UI changes

Exercising a UI change is a core part of the review, so a diff-only read of one is
incomplete.
When the repo has a PR preview or UI-verification skill, use it first: it holds the
sign-in, seeding, and state-switching steps, and the author can open the same URL.
Sign in with that script rather than asking the user, and drive its saved state with
Playwright.
Use Chrome when the user asks for it.
Use the preview's Storybook (irm: `/storybook/`) for states the app cannot easily reach.
Otherwise start the app locally (`run`), and say which you used in the `note`.

Drive each state the change touches (empty, one, many, failure, gated on and off,
desktop
width and 390 px), then try to break it beyond the happy path the PR description names.
`design-review` holds the checklist for what to judge and `browser-screenshots` the
capture mechanics.
A shared preview holds real credentials, so never create keys or users, send invites,
or trigger outbound email or webhooks there.

A sign-in page is no reason to drop the pass.
Use the repo's login script when it has one, drive the app with a scratch Playwright
script that loads the saved state, and delete the state afterwards.
Say up front that the browser is headless and where the screenshots are.

- Put a changed cell or control beside the old one, since a new affordance often
    truncates its column
- Submit every new picker or form untouched, because a prefilled default can write a
    value nobody chose
- Open each other place that shows the same field (item card, detail drawer, narrow
    width) and compare it with the ticket's list of surfaces

Attach a screenshot to a comment (as `![alt](attach:path)`, see the `second-look` skill)
when the finding is something a reader would otherwise have to reproduce: a layout,
clipping,
or state bug, a regression against the base, or a confirmed fix.
Skip one where text carries the point, such as a logic error, and for a clean screen
list
the states you drove in the review `note`.
Crop to the problem and wait for loading to finish.
The untracked-file rule above applies to the image files too.
Keep attached images in an `evidence-<n>/` folder under second-look's state directory
(`~/Library/Application Support/second-look/<host>/<owner>/<repo>/.second-look/` on
macOS), because the post reads them later and a scratch directory may be gone.
Reference them as `attach:<absolute path>`.

## Writing the comment

- Hedge the ask ("I think", "consider", a question with options), not the verdict.
    "I
    don't think this holds, because `sync_items` already takes the lock" still disagrees.
    A flat directive is only for the trivial and unarguable
- No praise or sign-off. The body gives your judgments and what you checked, and
    approving is the user's call
- Write for a peer: the observation and the ask, without the downstream consequence they
    would infer.
    Say what should happen
- Link the narrowest source and state its conclusion in one sentence instead of
    retelling it.
    Argue from why a rule exists, not its wording
- Audit every assertion in the hunk you opened, including the ones that did not prompt you
- Your own confusion is a finding worth reporting
- Start an optional, trivial comment with `Nit: `
- Name symbols, not `file:line`, and skip `(line ###)` cross-references unless genuinely
    ambiguous

## Replies and self-notes

A reply to a review on the user's PR acknowledges briefly, names the fix in one
sentence,
and adds a follow-up only if one exists.
A reply on someone else's bot thread must add something the thread lacks (a refutation,
a
corrected severity, a better fix, a run's output).
Mere agreement is a `skip`.
Point a thread a later commit or a higher PR already fixed at that fix instead of
restating it.
Preserve a leading `^` the user wrote on a bot reply, and never add or remove one.

Annotating the user's own PR for its reviewers is the `self-review` skill.

## After posting, and later passes

Submitting turns posted comments into `skip` and can delete `pr-<n>.toml`.
Check `gh api repos/{o}/{r}/pulls/{n}/reviews` before treating that as loss, and ask
before re-staging a posted review, since the author would see it twice.
Keep the batch file for the session either way.

Once the user hand-edits a comment it is settled: fix anchors or facts, never rephrase.

On a merged PR, prove inline comments still anchor with a throwaway PENDING review
(`POST .../pulls/{n}/reviews` with `commit_id` and one comment, no `event`), delete it,
and frame the findings as follow-up considerations.
