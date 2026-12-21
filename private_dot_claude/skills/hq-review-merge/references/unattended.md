# Unattended runs

Unattended means Kyle has not written in two hours (`coordinator`, "Attended or
unattended"), including a run that began attended.
A question that blocks a PR goes at the top of its description, in the user's voice, as
a
short list of what is blocked and the decision needed:
`${CLAUDE_SKILL_DIR}/scripts/blockers.py set <pr> --file <md>`.
It replaces any earlier block and leaves the rest of the body untouched.
This is the one sanctioned PR body edit, overriding the rules against editing
descriptions or raw `gh pr` calls.
Keep working everything the question does not block.
On later passes read the block and its replies first: act on an answer and run
`blockers.py clear <pr>` once nothing is left, or leave it without re-asking.
