# Splitting a stack that touches a security boundary

Where a repo keeps numbered security invariants, read them before you draw the stack,
because they decide the split as much as the layering does.
They come in two kinds.

A few are absolute: the breach costs more than any capability is worth, and nothing buys
them back.
The rest are risk-priced: the invariant names what full compliance would cost, what the
current shape gives up, and what stands in for the missing control.
"Cannot meet the invariant" asks which tier the change belongs in and what replaces the
missing control, and is no automatic no.

Three rules follow:

- A change that relaxes a boundary goes in its own PR, alone, at the bottom of the stack,
    because its reviewer's question ("which tier, and what buys it back?")
    differs from
    every other PR's, and a diff that answers both gets one of them skimmed
- That PR's description names the tier, the capability being bought, and the control
    standing in.
    A widening presented as a config change is the failure the tiering exists to prevent,
    so say the word
- Everything above it stays inside the paths the repo's policy already permits.
    Where a bot or policy file denies approval on some paths, keep those paths in the
    isolated PR so the rest of the stack is reviewable under the normal rules

A capability that runs untrusted code in a credential-free environment is ordinary work
and gets no security PR of its own.
Refusing to boot a stack or run a suite where the environment holds nothing to steal
buys nothing, so check what the environment holds before deciding which kind of PR you
are writing.
