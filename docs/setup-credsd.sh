#!/usr/bin/env bash
# Moves the AWS SSO profiles of one sso-session to credsd. Apple Silicon macOS only.
# To undo, run with --rollback-help.
set -euo pipefail

VERSION=v0.3.0
TOOL=aqua:aws/credential-daemon
TEAM_ID=94KV3E626L
SESSION=${SSO_SESSION:-Coverbase}
CREDENTIAL=$(printf '%s' "$SESSION" | tr '[:upper:]' '[:lower:]')
CONFIG=${AWS_CONFIG_FILE:-$HOME/.aws/config}
CREDS=$HOME/.local/bin/creds
REGISTRY=$HOME/.local/share/credsd-mise
MISE_CONF=$HOME/.config/mise/conf.d/credsd.toml
AGENT_CONFIG=$HOME/.aws/config.agent

die() { printf 'error: %s\n' "$*" >&2; exit 1; }

rollback_help() {
    cat <<EOF
To roll back to plain AWS SSO, in this order:
  1. Restore the config from before the migration (the oldest backup). This drops later edits:
       ls $CONFIG.bak-credsd-*
       cp <oldest backup> $CONFIG
     With no backup, recreate the profiles with: aws configure sso
  2. Remove "AWS_CONFIG_FILE" from any agent settings, such as ~/.claude/settings.json
  3. Sign in again: aws sso login --sso-session $SESSION
  4. Delete the credsd session and Touch ID key (the removal asks for approval):
       creds remove --credential $CREDENTIAL
       creds presence revoke
  5. Remove the service and its keychain key:
       credsd uninstall --user --purge-key --storage-backend data-protection-keychain
  6. Remove the install:
       mise uninstall $TOOL --all
       rm $MISE_CONF $CREDS $HOME/.local/bin/credsd $AGENT_CONFIG
       rm -r $REGISTRY
EOF
}

if [[ ${1:-} == --rollback-help ]]; then
    rollback_help
    exit 0
fi
(($# == 0)) || die "unknown argument: $1 (the only option is --rollback-help)"

[[ $(uname -sm) == "Darwin arm64" ]] || die "needs an Apple Silicon Mac"
command -v aws >/dev/null || die "install the AWS CLI first (brew install awscli)"
command -v mise >/dev/null || die "install mise first (brew install mise)"
[[ -f $CONFIG ]] || die "no $CONFIG; run 'aws configure sso' with session name $SESSION"

session_get() {
    awk -v header="[sso-session $SESSION]" -v key="$1" '
        /^\[/ { inside = ($0 == header); next }
        inside && $1 == key { sub(/^[^=]*=[ \t]*/, ""); print; exit }
    ' "$CONFIG"
}
start_url=$(session_get sso_start_url)
sso_region=$(session_get sso_region)
[[ -n $start_url && -n $sso_region ]] || die "no complete [sso-session $SESSION] in $CONFIG"

profiles=()
pairs=()
for profile in $(aws configure list-profiles); do
    [[ $(aws configure get sso_session --profile "$profile" || true) == "$SESSION" ]] || continue
    account=$(aws configure get sso_account_id --profile "$profile")
    role=$(aws configure get sso_role_name --profile "$profile")
    profiles+=("$profile")
    pairs+=("$account:$role")
done
printf 'Install credsd %s (pre-release) with mise as a user-scoped service.\n' "$VERSION"
cat <<'EOF'
AWS's warning: a user-scoped install keeps sealed key material under your user, where
any process running as you can copy it. AWS says to use it only if a system
install (a source build with sudo) is not an option.
EOF
if ((${#profiles[@]})); then
    printf 'Profiles to move to credsd (any process running as you can then fetch them):\n'
    for i in "${!profiles[@]}"; do printf '  %-20s %s\n' "${profiles[$i]}" "${pairs[$i]}"; done
fi
read -r -p "Continue? [y/N] " answer
[[ $answer == [yY] ]] || die "aborted"

mkdir -p "$REGISTRY" "$(dirname "$MISE_CONF")" "$HOME/.local/bin"
cat >"$REGISTRY/registry.yaml" <<'EOF'
packages:
  - type: github_release
    repo_owner: aws
    repo_name: credential-daemon
    asset: credsd-macos-aarch64.pkg
    format: pkg
    supported_envs: [darwin/arm64]
    files:
      - name: credsd
        src: credsd-component.pkg/Payload/Credsd.app/Contents/MacOS/credsd
      - name: creds
        src: credsd-component.pkg/Payload/Credsd.app/Contents/Resources/creds
EOF
cat >"$MISE_CONF" <<EOF
[settings]
aqua.registries = ["file://$REGISTRY"]

[tools]
"$TOOL" = "$VERSION"
EOF
mise install "$TOOL@$VERSION"
app=$(mise where "$TOOL@$VERSION")/credsd-component.pkg/Payload/Credsd.app
codesign --verify --deep --strict \
    -R="anchor apple generic and certificate leaf[subject.OU] = \"$TEAM_ID\"" "$app" ||
    die "$app is not signed by team $TEAM_ID"
spctl -a -t exec "$app" || die "$app rejected by Gatekeeper"
ln -sfn "$app/Contents/Resources/creds" "$CREDS"
ln -sfn "$app/Contents/MacOS/credsd" "$HOME/.local/bin/credsd"
"$app/Contents/MacOS/credsd" install --user --skip-security-warning
"$app/Contents/MacOS/credsd" status

# The client falls back to the system socket until the new daemon is listening.
for attempt in {1..50}; do
    "$CREDS" list >/dev/null 2>&1 && break
    ((attempt < 50)) || die "daemon did not answer; see ~/Library/Application Support/credsd/credsd.log"
    sleep 0.2
done

# A config holding only the ReadOnlyAccess profiles, for coding agents.
write_agent_config() {
    awk -v mark=" get --credential $CREDENTIAL " '
        function flush() { if (keep) printf "%s\n", block; keep = 0; block = "" }
        /^\[/ { flush(); block = $0 "\n"; next }
        /^credential_process/ {
            if (index($0, mark) && / --role ReadOnlyAccess /) { keep = 1; $0 = $0 " --agentic" }
        }
        /^(credential_process|region|output)[ \t]*=/ { block = block $0 "\n" }
        END { flush() }
    ' "$CONFIG" >"$AGENT_CONFIG"
    if [[ ! -s $AGENT_CONFIG ]]; then
        rm -f "$AGENT_CONFIG"
        echo "No ReadOnlyAccess profiles, so no agent config was written."
        return
    fi
    cat <<EOF
Read-only config for agents: $AGENT_CONFIG
  Claude Code: add to "env" in ~/.claude/settings.json
    "AWS_CONFIG_FILE": "$AGENT_CONFIG"
EOF
}

if ((!${#profiles[@]})); then
    echo "No profiles use sso_session $SESSION. credsd is installed."
    write_agent_config
    exit 0
fi

default=${pairs[0]}
allow=()
for pair in "${pairs[@]}"; do
    [[ $pair == "$default" ]] || allow+=(--allow-role "$pair")
done
"$CREDS" bootstrap --credential "$CREDENTIAL" aws-idc-sso \
    --start-url "$start_url" --sso-region "$sso_region" \
    --account-id "${default%%:*}" --role-name "${default#*:}" \
    ${allow[@]+"${allow[@]}"}

for pair in "${pairs[@]}"; do
    "$CREDS" --quiet get --credential "$CREDENTIAL" --account "${pair%%:*}" --role "${pair#*:}" \
        --format credential-process >/dev/null || die "credsd cannot serve $pair; $CONFIG is unchanged"
done

backup=$CONFIG.bak-credsd-$(date +%Y%m%d%H%M%S)
cp -p "$CONFIG" "$backup"
rewritten=$(mktemp)
mapping=""
for i in "${!profiles[@]}"; do mapping+="${profiles[$i]} ${pairs[$i]};"; done
awk -v mapping="$mapping" -v creds="$CREDS" -v credential="$CREDENTIAL" '
    BEGIN {
        n = split(mapping, rows, ";")
        for (i = 1; i < n; i++) { split(rows[i], f, " "); target[f[1]] = f[2] }
    }
    /^\[/ {
        name = $0
        sub(/^\[(profile[ \t]+)?/, "", name); sub(/\].*$/, "", name)
        moving = (name in target)
        print
        if (moving) {
            split(target[name], p, ":")
            printf "credential_process = \"%s\" --quiet get --credential %s --account %s --role %s --format credential-process\n", creds, credential, p[1], p[2]
        }
        next
    }
    moving && /^(sso_session|sso_account_id|sso_role_name|credential_process)[ \t]*=/ { next }
    { print }
' "$backup" >"$rewritten"
cat "$rewritten" >"$CONFIG"
rm -f "$rewritten"

restore() { cp -p "$backup" "$CONFIG"; die "$1; restored $CONFIG"; }
for profile in "${profiles[@]}"; do
    aws sts get-caller-identity --profile "$profile" >/dev/null || restore "profile $profile failed"
done

# Deletes the CLI's plaintext token cache, for every sso-session on this machine.
aws sso logout
aws sts get-caller-identity --profile "${profiles[0]}" >/dev/null ||
    die "credsd lost its session after logout; run: $CREDS login --credential $CREDENTIAL"

cat <<EOF

Done. ${#profiles[@]} profiles now use credsd. Previous config: $backup
  Session expired:   creds login --credential $CREDENTIAL
  Roll back:         run this script with --rollback-help (backup above)
  Touch ID approval: creds presence enroll   (then run the sudo command it prints)
EOF
write_agent_config
