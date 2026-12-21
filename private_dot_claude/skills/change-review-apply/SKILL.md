---
name: change-review-apply
description: Action a PR review (CodeRabbit's, another bot's, or a teammate's) by adversarially verifying each finding, fixing the whole class of problem rather than the cited lines, committing incrementally, and replying, resolving, and rocketing the review. Use when asked to apply, address, or action review comments, whoever left them.
---

# Apply a PR review

`~/.config/my_config/ai-cr-review.py` (call it by absolute path) reads a review's
findings, joins each to its thread, and posts the verdicts back.
A CodeRabbit review's findings come from the collapsed
`🤖 Prompt for all review comments with AI agents` block in its body.
Any other review, bot or human, has no such block, so every open thread tied to it
becomes a finding with the thread's own comment as the prompt.
Your job is steps 2 through 6: decide what is real, escalate what is out of scope, fix
what is in scope, commit, and write the replies.
In the work org's repos, requesting HQ rounds, handing fixes to HQ, and merging follow
`hq-review-merge`.

A bot's review is yours to close out: post and resolve its threads without asking.
On a human's review, resolve and rocket freely, but a reply goes out only after they say
yes (Step 6).

## Step 1: Fetch every pending review, then action each one

```sh
~/.config/my_config/ai-cr-review.py fetch --pr N > cr-review-<repo>-<N>.json
```

Name the file by repo and PR, never a shared name like `cr.json`, because parallel
agents share one scratchpad.
Check that the output's `repo` and `pr` match the PR you are working.

`fetch` with no `--review-id` returns every un-acked bot review on the PR (CodeRabbit,
HQ, a linter, a security scanner) under a top-level `reviews` array.
Work through the array oldest first, applying steps 2 through 6 per entry.
A review that lands after this `fetch` ran (a push mid-session drawing a new pass) is
not
in the array, so re-run `fetch` once the batch is done.
Pass `--review-id` to action one specific review, which is how you reach a human's
review (the default array holds only bot reviews).

Check whether anything is buried, including a human review:

```sh
~/.config/my_config/ai-cr-review.py status     # add --pr N for another PR
```

Its `pending` key lists every review, bot or human, with no rocket reaction and an
unresolved thread or a CHANGES_REQUESTED verdict.
An entry with `open_threads: 0` has no thread to reply into (general feedback in the
review body), and its text comes back quoted in `body`.
Nothing to resolve, but answer it: where it asked or claimed something, answer point by
point in the actions file's top-level `body_reply` (Step 6), which `apply` posts as one
labeled PR comment linking the review, before the rocket.
Answer a numbered list in a review body (HQ's open questions) by number.

Its `open_checkboxes` key lists the unchecked boxes in the PR description, its
`AI Summary:` comment, and each review's body, each tagged with its `source`.
Settle a `description` or `summary` box with `tick` as `change-review-apply-retroactive`
describes, since the same `auto`, `asked`, and `open` rules apply before a merge as
after
one.

Read these keys per review before starting work on it:

- `review.author` and `review.is_bot` select the posting rule in Step 6
- `findings` is the work list, each with `thread_id`, `comment_id`, `path`, `start`/`end`,
    and the reviewer's `prompt`
- `outside_diff` holds findings raised outside the diff.
    Real work with no thread to reply to or resolve, handled by Step 3's escalation
- `unmatched_findings` and `unclaimed_threads` are a block item with no thread, or a
    thread no item claimed.
    Read the thread on GitHub: if it is only the anchor drifting after an unrelated edit,
    it needs nothing, otherwise it goes through Step 3's escalation
- `unparsed_prompt_lines` means CodeRabbit changed the block format.
    Stop and report it
- `other_open_threads` are open threads tied to a different review.
    Out of scope for this entry (they are that review's own `findings` once you reach
    it), but a real one still goes through Step 3

The PR branch is usually not the checked-out `HEAD`.
Check the current tree is clean (`git status`), then check out the branch directly in
the
current checkout.
Never use a git worktree.
If `branch.worktree` shows the branch already checked out elsewhere, stop and report it.

## Step 2: Verify each finding adversarially

Judge each finding with `references/challenging-bot-findings.md` (its checklist, reply
shapes, and per-round quality notes apply to every review, bot or human).
Read the current file and pick the verdict:

- `fixed`: the finding is real and the whole class is fixed
- `stale`: a later commit already fixed it.
    Cite the commit or line
- `wrong`: the premise misreads the code (a guard it did not see, a caller that cannot
    pass that value, a library contract it assumed).
    Give the specific reason
- `policy`: the fix conflicts with the repo's `AGENTS.md`/`CLAUDE.md` or a project skill
    (CodeRabbit often suggests explanatory inline comments, docstrings on private
    helpers, layering violations, or hand-rolled versions of a shared component).
    Do the policy-compliant equivalent and mark it `fixed`, or skip it as `policy`
- `answered`: the thread asked a question rather than naming a defect.
    The reply is the answer
- `noted`: the thread is an FYI or a suggestion with nothing to change.
    Say what it was checked against

## Step 3: Escalate what is out of scope

`outside_diff`, `unmatched_findings`, `unclaimed_threads`, `other_open_threads`, and any
Step 2 finding that names a real defect in a file this PR does not touch must not be
dropped into a report.
Once Step 2's verdicts are in, collect every one still real and ask the user once, with
the whole list, whether each becomes a Linear ticket or lands on a branch (a follow-up
commit here, a branch stacked on this one, a branch off main).
Check for an existing ticket or thread on the same defect first and link that instead of
proposing a duplicate.

Two things are not escalations.
Line drift: an anchor that moved after an unrelated edit in the same push lands in
`unmatched_findings` or `unclaimed_threads`, and a thread marked `is_outdated: true` was
resolved by the edit that moved it.
A small, real fix in a file this PR already touches goes through Step 4, and Step 6's
rocket closes it out with no reply posted.
Escalate only when the file sits outside the PR's diff, or the fix wants its own review.

## Step 4: Fix the class, not the line

Fix every instance of the same defect inside the PR's diff, then say what you widened
and why: the bare `except:` flagged at one call site and its three siblings in the
module,
the missing cancellation guard on one path and the others through the same executor, one
unbound exception variable and every other swallowed exception in the file, a test fake
that does not mirror the real guard and the others in that module drifting the same way.
Stay inside the PR's scope (a defect in a file this PR does not touch goes through
Step 3).

Before widening across instances, check whether the fix belongs a level up.
List what each caller already holds (an ID it resolved, a payload field, a check it
ran).
When the code re-derives something a caller already knows, or grows one branch per input
shape seen today, pass the known value down instead.

## Step 5: Commit, validate, and push

Commit incrementally, one logical fix per commit, Conventional Commits in the casing the
repo's `git log` uses.

Run the narrowest test for what you touched as you go, then the repo's full
format/typecheck/test ladder once over the combined diff (a repo QA skill, when there is
one, picks the gates).
Report failures verbatim, and never call a finding fixed on the strength of the edit
alone.
Then run slop-strata and detest once each per `references/slop-and-detest.md` and record
each finding's resolution (fixed now, follow-up PR, or accepted with a reason) in the AI
Summary.
Neither blocks the push.

Push the branch once, before any reply goes out: `git push` in a plain git checkout, or
`jj git push --bookmark <name>` when `.jj/` is present.
This applies to a bot's review and a human's.
`apply` refuses while the PR branch holds commits the PR does not.

## Step 6: Post the verdicts

Write one action per finding into `pr-<number>-<reviewer>-<review_id>-actions.toml` in
the
checkout (one file per entry in `fetch`'s `reviews` array, never a shared file), then
apply each once its fixes are pushed:

```toml
review_id = 4910562275
replies_approved = true

[[actions]]
thread_id = "PRRT_..."
verdict = "fixed"
reply = "_Bot investigation, validate before acting._\n\nMoved the org check into `require_scope` so every caller gets it."

[[actions]]
thread_id = "PRRT_..."
verdict = "wrong"
reply = "_Bot investigation, validate before acting._\n\nThe guard above already rejects None, so this path cannot raise."
```

```sh
~/.config/my_config/ai-cr-review.py apply --file pr-13942-coderabbit-actions.toml
```

`replies_approved = true` applies to human reviews only, and only once they have said
yes.

A bot's review: run `apply` straight away, no confirmation.

A person's review: draft every reply, then put the full text in front of the user with
`AskUserQuestion`.
Set `replies_approved = true` only after they say yes (the script refuses the batch
without it whenever an action carries reply text, which every action does).
Answer a human thread rather than bare-resolving it.
The `_Bot investigation, validate before acting._` first line stays on here too.

The script refuses the whole batch before posting anything when a `thread_id` does not
belong to that review, a finding has no verdict, or an action carries no reply.

Every finding gets a reply, and every reply's first line is
`_Bot investigation, validate before acting._`.
That holds for a `fixed` verdict as much as for a skip, on a bot's thread and a human's.

Keep it to one sentence after the prefix, in the user's voice under the `change-review`
skill's rules: name the change, do not re-explain the bug.
Say where the fix went whenever the thread's own diff does not show it (a shared helper,
a sibling call site, another file).

The 🚀 on each review's body signals that review was actioned.
It lands last for that review and never lands if one of its threads failed.
Post it per review as you finish that entry, without holding rockets back until the
whole
`reviews` array is done.

When every real finding was threadless (nothing in `findings` needs a verdict), the
actions file carries just `review_id`, plus `body_reply` when the body asked or claimed
something, and `apply` posts the rocket with `0 actioned`.
`body_reply` takes the same `_Bot investigation, validate before acting._` first line
and, on a person's review, the same `replies_approved` gate as a thread reply.

## Report

One section per review actioned, each leading with its review id and a
one-line-per-finding
verdict table, then the broader fixes you added beyond its block.
After all of them, one shared list of what Step 3 escalated and where it landed (ticket
link or branch), then the gate results.
Keep it to the lines that change the user's next action.

End with the reviewer-quality notes the reference asks for (`hq_findings`) when the
reviewer was HQ.
