# Voice examples

Before/after pairs, the tic catalog, and rewrite recipes behind the `writing-voice`
skill.
The "After" passages under Review comments and Thread replies are the user's own words,
so they double as voice samples.
Read this when rewriting existing prose, drafting landing copy, or when a draft keeps
failing the same way.

## The six rules, applied

- Before: "Comprehensive error handling has been implemented across all API endpoints to
    ensure robust and reliable performance."
- After: "We added error handling to every API endpoint."

More pairs:

- Before: "This utility facilitates the seamless synchronization of configuration state."
    → After: "This syncs config."
- Before: "In order to leverage the new caching layer, users must first initialize the
    client."
    → After: "To use the cache, initialize the client first."
- Before: "It should be noted that the migration was successfully completed."
    → After: "The migration is done." (or, if something failed, say what)
- Before: "We are excited to announce a host of powerful new capabilities."
    → After: name the capabilities.

## The tic catalog

Cut these on sight. One hit means rewrite the sentence, not swap the word.

- Achievement and marketing: comprehensive, robust, seamless, powerful, cutting-edge,
    best-in-class, effortless, elegant, delightful, leverage, utilize, facilitate, enable,
    ensure, unlock, streamline
- Session-report slop: "Successfully", "Perfect!", "Great!", emoji checkmarks, "I've gone
    ahead and", walls of bullets where three sentences would do
- Throat-clearing openers: "It's worth noting that", "It should be mentioned that", "In
    today's fast-paced world", "At its core", "Simply put"
- Hedge-stacking: "may potentially", "could possibly", "somewhat generally"
- Filler intensifiers: "very", "really", "quite", "extremely", "incredibly"
- Borrowed-vivid verbs: "land"/"lands"/"landed", "paint"/"paints", "reach for", "dive
    into", "unpack", "tee up", "spin up".
    Each has a plain replacement: a value *is returned* or *comes back*, a step *renders*
    or *shows* an icon, you *use* a tool, you *read* a file, you *explain* a design, you
    *set up* a stack.
    "Wire up" / "wired up" is the user's own usage and stays.
    The verb bans govern drafts written for the user, never prose they already wrote
- Unnamed-scope qualifiers: "too", "also", "as well" tacked onto a claim without saying
    what else is in scope.
    Bad: "Might be worth adding it there too."
    Good: "Might be worth adding it to the compose-file list, since that's the other place
    someone would look for it."
- Evidence recitation: quoting timestamps, counts, and source text into a comment as
    though building a case the reader will contest.
    Name the thing and the doubt, keep the one number that prompted it, and cut the rest
- Inferred-consequence clauses: closing on what the reader will feel or do about the
    finding ("anyone working the ledger will stop here").
    End on the ask
- Open questions with no proposed answer: ending on a bare "should we do X?"
    State the lean, then ask for confirmation: not "should we reconcile these two docs?"
    but "I'd point the other doc at this one, does that hold, or is there a reason to keep
    them separate?"

### Corrective juxtaposition (the worst one)

The "not X, but Y" family. State Y directly.

- Bad: "This isn't just a linter, it's a whole workflow."
    → Good: "This is a workflow." (or: "This started as a linter.
    It now runs the full
    commit workflow.")
- Bad: "It's not about speed, it's about correctness."
    → Good: "It optimizes for correctness over speed."
- Bad: "We didn't just fix the bug, we rethought the abstraction."
    → Good: "We reworked the abstraction, and the bug is gone as a result."

If the contrast carries real information, give X and Y their own plain sentences.

## Rewrite recipes

Each keeps facts, numbers, and names unchanged.

### Existing README / docs / post

> Rewrite this text applying the six rules.
> First list every violation: each stale phrase, each long word with its short
> replacement, each cuttable word, each passive construction.
> Then give the rewrite. Keep every fact, number, and name unchanged.

### Commit messages and PR descriptions

> State what changed and why in plain words.
> No achievement language, no "comprehensive", no "robust".
> Apply the six rules. A reviewer should know what this does in one read.
> Summary first, then bullets, explain why not just what.

### Landing / hero copy

> Rewrite under the six rules. One concrete claim per line, short words, active voice.
> Run the swap test on every line: if a competitor could paste it onto their page
> unchanged, rewrite it or cut it.

### Progress / session reports

> Report in plain sentences: what changed, what failed, what comes next.
> No emoji checkmarks, no "Successfully", no "Perfect", no wall of bullets.
> Start with the few lines that change the next action; add detail only when it does.

### Review comments

Open with the problem in plain words, not with a finding.
Propose the fix as "maybe we could" or a question carrying a lean.
Vary the shape across a batch.
Cut what the author can see for themselves; keep what they cannot (a ticket's current
status, a duplicate someone else filed, a merge date the author has not checked).

Conversational check tags ("right?", "either", "I think") invite correction inside the
sentence.
A doubt that survives goes in a trailing parenthetical ("(unless there is more to
address here?)")
rather than qualifying the claim before it.

> Rewrite this review comment. Open with the problem, not the finding.
> Replace any retelling of a source with a link to the exact place in it.
> Cut any clause about what the reader will conclude or do.
> Offer the fix as a maybe, and say what should happen instead of what breaks downstream.

Before, from a review of a status table:

> This row sits exactly on the qualifier. The alarm went off at 10:11 and cleared at
> 10:26, which is the 15 minutes the policy grades on, and the scope column says every
> user saw failures.
> Graded low with no owner named. If the alarm window is the evidence,
> it reads like the higher grade right at the boundary; if the window overstates the real
> loss, maybe say so in the cell, because anyone working the summary will stop here.

After:

> I'm not sure this should be the higher grade either, because it cleared almost exactly
> within the window, right?
> The linked fix also merged three weeks earlier, so the line about a fix not landing
> looks wrong (unless there is more to address here?).

The first one used a spatial metaphor for a plain fact, joined clauses with a semicolon,
retold evidence the reader can open, and closed on what the reader will do.
It also missed the second, checkable error in the same cell.

### Thread replies

Before, a reply to a teammate's incident write-up:

> *The jit pins started Monday, and the fix held.* Prod's first `set_config` pin was at
> 11:53 AM PT Mon Dec 7, 34 minutes before the first alarm, and stage started at 11:57.
> New connections stayed flat while prepared-statement pins rose 17×.
> stage-eu started at 3:00 PM PT Tue Dec 8 on images it had run unchanged since Dec 4,
> with no deploy.
> My best guess is an RDS Proxy change on AWS's side.
> Nothing public confirms it.
> Since the fix: one `set_config` pin in 8.7 hours on Wednesday, prepared-statement pins
> down 96% against the same hours Tuesday, and pinned sessions back to a normal weekday.

After, as the user posted it:

> • My best guess is that jit-pinning wasn't an issue for us until an RDS Proxy change on
> AWS's side rolled out region by region because us-east-1 and our eu account saw the
> pinning appear at different times with no obvious code change on our side, but I
> haven't found any public corroboration.
> I confirmed that your fix has a >95% reduction for US (not yet in the EU region)!

The first one opened with a bold header that makes a reply read as a report, gave five
supporting facts where one ("different times, no code change") carries the argument,
and reported the reader's fix as a measurement instead of crediting them.

Before, on a source of oversized statements:

> `POST /v1/assessments/query` has sent only 75 oversized statements since Dec 8, so its
> caller stopped.
> [...] psycopg 3 covers all of them, so I'd fold the first ticket into
> the second.

After:

> `POST /v1/assessments/query` has sent only 75 oversized statements since Dec 8, but no
> apparent change on our end.
> [...] But those should all be addressed by your psycopg 3
> upgrade and the tickets can be marked duplicated/resolved-by that upgrade

The first one stated a cause the count cannot show ("so its caller stopped"), and "I'd
fold" made the reader's ticket the writer's decision.
The user also dropped a paragraph estimating an upgrade's downtime (it belonged to the
meeting the thread was preparing for) and a line about which tickets already covered an
alarm (process, not a finding).
