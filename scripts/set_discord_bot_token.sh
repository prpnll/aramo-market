#!/bin/zsh
# Sends the "Aramo Alerts Relay" Discord bot token straight to the server (0600, owned by the relay's user).
# The token is never shown, never saved on this Mac, and never put on a command line.
set -u
F=/workspace/maple/hits-page/secrets/discord-bot.token

echo "Paste the Discord bot token, then press Return (nothing will show):"
read -rs TOKEN
echo
TOKEN="${TOKEN//[[:space:]]/}"
if [[ ! "$TOKEN" =~ '^[A-Za-z0-9_-]{20,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{20,}$' ]]; then
  echo "That doesn't look like a Discord bot token (three parts separated by dots). Nothing was saved."
  unset TOKEN; exit 1
fi

print -r -- "$TOKEN" | ssh aramo "umask 077; cat > $F.new && chown aramo:aramo $F.new && chmod 600 $F.new && mv $F.new $F && wc -c < $F"
rc=$?
N=${#TOKEN}; unset TOKEN
if [[ $rc -ne 0 ]]; then echo "Saving on the server failed. Nothing changed."; exit 1; fi
echo "Saved on the server ($N characters). Starting the relay..."

ssh aramo 'systemctl restart aramo-relay; sleep 10; systemctl is-active aramo-relay; tail -n 6 /workspace/maple/hits-page/logs/relay.log'
echo
echo "Look for 'READY' and 'alerts_channel_visible=True' above. Tell Claude when you're done."
