#!/bin/zsh
# Stores the mesos.watch API token in the macOS login keychain.
# The token is typed at a hidden prompt: it never appears on screen,
# in shell history, in a file, or in the process list.
set -u
SERVICE="mesos.watch-api"
ACCOUNT="claude"

print "Paste your mesos.watch token (starts with mw_) and press Return."
print "Nothing will show while you paste. That is normal."
read -rs "TOKEN?Token: "
print ""

if [[ -z "$TOKEN" ]]; then print "No token entered. Nothing saved."; exit 1; fi
if [[ "$TOKEN" != mw_* ]]; then print "That does not start with mw_. Nothing saved."; unset TOKEN; exit 1; fi

# Only accept token characters, so the value is safe inside the quoted command below.
if [[ ! "$TOKEN" =~ '^mw_[A-Za-z0-9_-]+$' ]]; then
  print "The token has unexpected characters (or a space/newline got pasted). Nothing saved."; unset TOKEN; exit 1
fi

# Replace any older copy, then add the new one. The command is sent to `security -i`
# on standard input, so the token is never an argument and never read from the keyboard twice.
security delete-generic-password -s "$SERVICE" -a "$ACCOUNT" >/dev/null 2>&1
print -r -- "add-generic-password -s $SERVICE -a $ACCOUNT -l \"mesos.watch API token (Claude)\" -w $TOKEN" | security -i >/dev/null 2>&1
if [[ "$(security find-generic-password -s "$SERVICE" -a "$ACCOUNT" -w 2>/dev/null)" == "$TOKEN" ]]; then
  print "Saved to your login keychain as \"$SERVICE\" (${#TOKEN} characters)."
else
  security delete-generic-password -s "$SERVICE" -a "$ACCOUNT" >/dev/null 2>&1
  print "Saving failed. Nothing was stored."; unset TOKEN; exit 1
fi
unset TOKEN

print "Checking it against mesos.watch (uses 1 API call)..."
/bin/zsh "${0:A:h}/check_mesos_token.sh"
