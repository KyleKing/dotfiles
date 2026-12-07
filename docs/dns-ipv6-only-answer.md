# ECONNREFUSED from an IPv6-only DNS answer

Symptom: Claude Code reports
`API Error: Connection refused — a firewall or proxy may be blocking it (ECONNREFUSED)`
while the machine otherwise has
working network.
The failure is per-hostname, not per-app — `curl` to the
same host fails identically; browsers may keep working because they bypass
mDNSResponder with their own resolver.

## Diagnosis

Compare three layers and find the one that disagrees:

- `dig +short A <host> @<nameserver>` — what the server says, skipping the
    system resolver entirely.
- `dscacheutil -q host -a name <host>` — what apps actually get.
    The broken
    state shows `ipv6_address:` with no `ipv4_address:`.
- `curl -4` / `curl -6` — which family connects.

With only an AAAA cached and no working IPv6 (no global `inet6` on `en0`, all
v6 default routes pointing at dead `fe80::` gateways on `utun` interfaces),
the connect fails immediately and surfaces as refused.

## Fix

`fix-dns` (in `private__mac.sh`) flushes the cache and restarts
mDNSResponder.

## Likely cause

Tailscale is the prime suspect, unproven: its macOS network extension
installs [MagicDNS](https://tailscale.com/kb/1081/magicdns)
(`100.100.100.100`, `fd7a:115c:a1e0::53`) as resolver #1 and owns the dead
`utun` v6 routes.
A flap or reconnect can leave mDNSResponder holding only
the AAAA after the A query failed transiently.
Capture `scutil --dns` and
`dscacheutil` output before resetting if it recurs — resetting first
destroys the evidence.

## If it recurs

- `tailscale down && tailscale up` clears the extension's state.
- `tailscale set --accept-dns=false` removes Tailscale from resolution
    entirely, at the cost of `*.ts.net` name resolution.
- `NODE_OPTIONS=--dns-result-order=ipv4first` makes Node prefer the A record
    when both exist; it does not help when only AAAA is returned.
