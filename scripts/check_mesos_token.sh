#!/bin/zsh
# Reads the token from the keychain and makes one authenticated call.
# Prints only the HTTP status and the reply, never the token.
SERVICE="mesos.watch-api"; ACCOUNT="claude"
TOKEN=$(security find-generic-password -s "$SERVICE" -a "$ACCOUNT" -w 2>/dev/null) || { print "No token in the keychain."; exit 1; }
# Header is fed to curl on stdin (-H @-) so the token is not in the process list.
OUT=$(print -r -- "Authorization: Bearer $TOKEN" | curl -s -w '\nHTTP %{http_code}' -H @- https://api.mesos.watch/v1/credits)
unset TOKEN
print -r -- "$OUT" | head -c 600; print ""
[[ "$OUT" == *"HTTP 200" ]] && print "Token works." || print "Token did not work (see the status above)."
