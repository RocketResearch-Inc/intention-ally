#!/bin/sh
# Local, checksum-published launcher. No remote shell, sudo, key or model call.
set -eu
umask 077
base=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
if [ "${1:-}" = "--help" ]; then
  printf '%s\n' 'Intention Ally agent setup' 'Usage: sh START.sh --bootstrap --consent-install [--harness auto|codex|claude|both] [--no-connect]' 'Use --bootstrap --inspect for a no-change check. Without --bootstrap, install only the skill/MCP adapter.' 'This launcher uses the app’s private Python when available.'
  exit 0
fi
bootstrap=no
if [ "${1:-}" = '--bootstrap' ]; then bootstrap=yes; shift; fi
python=''
case $(uname -s) in
 Darwin)
  for app in "$HOME/Applications/Intention Ally.app" '/Applications/Intention Ally.app'; do
   recipe="$app/Contents/Resources/recipe/RECIPE.json"
   if [ -f "$recipe" ]; then
    pin=$(shasum -a 256 "$recipe"); pin=${pin%% *}; short=$(printf '%.12s' "$pin")
    candidate="$HOME/Library/Application Support/Compair/alpha-a44-$short/runtime/python/bin/python3.14"
    if [ -x "$candidate" ]; then python=$candidate; break; fi
   fi
  done
  ;;
 Linux)
  candidate="${XDG_DATA_HOME:-$HOME/.local/share}/compair/intention-ally/core/runtime/python/bin/python3.14"
  if [ -x "$candidate" ]; then python=$candidate; fi
  ;;
 *) printf '%s\n' 'This setup supports Apple-silicon macOS and Ubuntu 24.04 AMD64.' >&2; exit 2;;
esac
minimum=11
if [ "$bootstrap" = yes ]; then minimum=9; fi
if [ -z "$python" ] && command -v python3 >/dev/null 2>&1; then
 if python3 -c "import sys;raise SystemExit(sys.version_info<(3,$minimum))" 2>/dev/null; then python=$(command -v python3); fi
fi
if [ -z "$python" ]; then
 if [ "$bootstrap" = yes ] && [ "$(uname -s)" = Darwin ]; then
  exec /bin/sh "$base/scripts/bootstrap-macos.sh" "$@"
 fi
 printf '%s\n' 'Install and open Intention Ally first: https://www.compair.sh/#alpha' 'Then run this launcher again. The app includes the Python this setup needs.' >&2
 exit 2
fi
if [ "$bootstrap" = yes ]; then exec "$python" -B "$base/scripts/bootstrap.py" "$@"; fi
exec "$python" -B "$base/scripts/install.py" "$@"
