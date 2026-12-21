# Splitting a stack that touches a security boundary

Where a repo keeps numbered security invariants, read them before you draw the stack.
They come in two kinds:

- Absolute: the breach costs more than any capability is worth
- Risk-priced: the invariant names what full compliance would cost, what the current shape
    gives up, and what stands in for the missing control.
    "Cannot meet the invariant" then asks which tier the change belongs in and what replaces
    the missing control

Rules:

- Put a change that relaxes a boundary in its own PR, alone, at the bottom of the stack
- Name the tier, the capability being bought, and the control standing in, in that PR's
    description.
    Say the word "widening" when it widens, even if the diff looks like a config change
- Keep everything above it inside the paths the repo's policy already permits.
    Where a bot or policy file denies approval on some paths, keep those paths in the
    isolated PR

A capability that runs untrusted code in a credential-free environment is ordinary work
and gets no security PR of its own.
Check what the environment holds before deciding which kind of PR you are writing.
