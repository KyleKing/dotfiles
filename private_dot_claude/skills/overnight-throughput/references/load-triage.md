# Triage machine load

Run this when load stays above the core count (`sysctl -n hw.ncpu`).

1. `uptime`, then `ps -Ao pid,ppid,pcpu,pmem,etime,comm -r | head -25` and the same
    sorted by memory (`-m`)
1. Sort what you see into three groups.
    Test fan-out under a lane (pytest-xdist workers, test Postgres servers, Playwright or
    Camoufox browsers) is expected: wait for the gate to end and cap new ones.
    System daemons (`fseventsd`, `mds`, endpoint-security agents) are not ours: report
    them and never touch them.
    An orphan (PPID 1, long `etime`, high CPU) is the suspect
1. Before killing an orphan, prove it is ours and idle with `ps -p PID -o lstart,command`
    and `lsof -p PID` for its cwd and output files.
    It qualifies only when it writes to this session's task directory (or a lane this
    session owns) and its parent task is stopped or finished.
    A `python3 -` reading a deleted stdin file after a stopped background task is the
    usual case
1. Send SIGTERM, recheck, and use SIGKILL only if SIGTERM failed.
    Never kill a process owned by another session, the user's own tools (browser, editors,
    `claude`), or anything you cannot trace to this session.
    Put it on the goals file's Waiting on Kyle list instead
1. Fix the cause: give every `Monitor` and `run_in_background` loop a bounded count or
    deadline, because stopping a task does not always stop its children
1. At session end, list orphans (`ps -Ao pid,ppid,etime,command | awk '$2==1'`) and clear
    the ones you made
