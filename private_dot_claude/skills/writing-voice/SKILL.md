---
name: writing-voice
description: The user's writing voice for prose they author (README and docs text, PR and commit descriptions, proposals, design docs, Slack and email messages, review comments). Use when drafting or rewriting human-facing prose, when a draft reads like AI wrote it, or when relaying research output into a human-facing surface. CLAUDE.md carries the hard rules, and this carries how to sound like the user.
---

# Writing voice

CLAUDE.md holds the floor: Orwell's six rules, the corrective-juxtaposition ban, and the
mechanical rules.
This skill covers what rules cannot reach.
A draft can pass every rule and still read as generated, because avoiding the same
things every time produces the same shape every time.

## What this governs

Prose the user authors: messages, replies, docs, and comments in their own words.

When relaying your own research or analysis, write one framing sentence in their voice
(why it is here, what the reader should do with it), then paste the analysis verbatim in
a fenced block or a clearly attributed section.
The rules below govern their words, never the quoted block.

A repo's own voice wins for its product copy and bot output (irm's `unslop`, a
`DESIGN.md`, a team style guide).

## Imitate samples, then check rules

Before drafting anything longer than a line, read two or three real passages of the same
format, then write the new piece the way that writer would.

- Use text the user wrote or rewrote by hand: the "After" passages under Review comments
    and Thread replies in [voice-examples.md](voice-examples.md), their own Slack messages
    (`from:me`), and review comments they posted.
    Text that opens with `AI Summary:` or `_Bot investigation, validate before acting._`
    is generated and never counts as a sample
- Take different samples each time, so drafts don't converge on the same openings
- Copy the moves, never the sentences: how they open, how much evidence they keep, where
    they hedge, how they ask

The samples show these moves:

- Open on the point or the problem and skip the setup
- Credit other people's work by name
- Keep the one number that proves a claim and drop the rest
- Put a doubt in a short trailing aside or a check tag ("right?", "I think") rather
    than a hedge in front
- Write longer, looser sentences than a model does, with "because" and "but" doing the
    joining

## Vary the shape

Pick the shape from the content and the reader, not from a template of a bold header,
three bullets, and a closing line about next steps:

- One point gets a sentence, and a reply to one question gets the answer and nothing else
- Several unrelated points get bullets, and a chain of reasoning gets a paragraph
- Headers belong to documents, not to messages
- Start where this piece needs to start, so two drafts in a session rarely open the same
    way

For anything the user will post under their name that runs longer than a few lines,
offer two drafts in clearly different shapes (a short paragraph and a bullet list, or
answer-first and context-first).
Never draft more than one version of a short reply.

## Check the draft, mechanically and then by ear

Run the hard bans as a check after drafting, not as a list to write toward:

```sh
python3 ~/.claude/skills/writing-voice/scripts/tells.py draft.md   # or pipe the draft on stdin
```

It flags dashes, corrective juxtaposition, semicolons joining clauses, bold lead-in
bullets, trailing periods on bullets, and the common achievement and filler words.
A hit means rewrite the sentence, never swap the word.
A clean run proves nothing about voice.

Then read the draft aloud as if telling a colleague on a call.
If you would never say it, rewrite it.

To judge whether a draft sounds like the user, compare rather than score.
Put it beside a real sample of the same format and ask which reads as the user's, or
check yes/no questions one at a time ("does it open on the point?", "is every number one
the reader needs?").
Never use a 1-to-10 "how AI does this sound" score.

## Hollow is slop too

Inflated prose reaches for marketing words, metaphors, and flourish, and the checker
catches most of it.
Hollow prose is plain and says nothing ("everything in one place" names a feeling about
a page instead of what it shows), and no checker catches it.
Write toward the fact first.

Signs of hollow prose: a sentence that could sit unchanged in another doc, a vague link
word ("associated with") where the relation is known, a sentence under a heading that
restates the heading, an unnamed actor when the actor matters, and over-compression
(arrows and dropped articles inside a sentence).

When a sentence needs a fact you do not have (a count, a cause, a time), leave a marked
slot and ask.
Never invent the number.

## Rejecting a draft

When a draft reads wrong, name the exact reason it failed (which rule, which move) and
hold that reason for the rest of the session.
"Opened with 'it's not just X'" is a reason, and "sounds like AI" is not.

## Replying in a thread (Slack, feedback on someone's write-up)

- One finding per bullet, in one to three sentences, with no bold topic headers
- Credit the reader's work inside the finding it supports ("your fix cut it by more than
    95%"), and frame the next step as their work closing it
- Keep the claim and the one number that proves it, and leave the method for when
    someone asks
- Mark an inference in the user's own words ("my best guess", "not yet verified").
    The no-hedge rule cuts caveats nobody needs, never the line between measured and
    guessed
- Report what the data shows, never a cause it cannot show
- Leave out topics that belong in another forum and notes about who owns what
- Recommend through the reader's ticket rather than "I'd fold X into Y"

Check every time and zone against the source before handing the draft over, because the
user retypes ranges by hand.

## Review comments

Open with the problem in plain words, and offer the fix as a "maybe we could" or a
question that carries your lean.
Cut what the author can see for themselves and keep what they cannot (a ticket's status,
a duplicate, a merge date they have not checked).
Vary the shape across a batch so the review does not read as a template.
The `change-review` skill has the rest.

## Proposals and longer docs

Problem first, then the options considered, then the decision.
Trim to what the decision needs and link the rest.
Keep at most one or two collapsed `<details>` sections, and tables under about 120
characters wide with detail in prose.
Name concepts with common terms (responsibility, contract, extension point) rather than
coined metaphors.
For an abstraction, show thin pseudo-code of current and target.
For diagrams, load the `mermaid-diagrams` skill.
