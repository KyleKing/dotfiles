# Machine load and GitHub budget

Check `uptime` against `sysctl -n hw.ncpu` and `memory_pressure -Q` before each
dispatch,
and cap concurrent local gates at what the laptop carries
(`~/.claude/projects/-Users-kyleking-Developer-coverbasedev/memory/resource-pressure.md`).
Never run a full local gate (`mise run ci`, a full irm suite), because three at once
reached a load of 102.
Targeted tests only, and tell every agent so.

## Triage high load

1. `ps -Ao pid,ppid,pcpu,pmem,etime,comm -r | head -25`, and the same with `-m`
1. Test fan-out under a lane (pytest-xdist workers, test Postgres, Playwright or Camoufox)
    is expected: wait for it and cap new gates.
    System daemons (`fseventsd`, `mds`, endpoint-security agents) are not ours.
    An orphan (PPID 1, long `etime`, high CPU) is the suspect
1. Kill an orphan only when `ps -p PID -o lstart,command` and `lsof -p PID` show it
    writes to this session's task directory or a lane this session owns, and its parent
    task ended.
    SIGTERM, then SIGKILL only if SIGTERM failed.
    Never touch another session's processes or Kyle's tools.
    Put them on the board instead
1. Give every `Monitor` and `run_in_background` loop a count or deadline, because stopping
    a task does not always stop its children.
    At session end, clear the orphans you made
    (`ps -Ao pid,ppid,etime,command | awk '$2==1'`)

Postgres "No space left on device" with free disk is full SysV shared memory: remove
zero-attach segments whose creator PID is dead (`ipcs -m -o -p`, `ipcrm -m`).

## GitHub budget

The shared token rules are in `~/.claude/CLAUDE.md` under "GitHub API budget".
Prefer one `gh pr list --json` over per-PR calls, check before a burst, and wait for the
reset instead of retrying a 403.
