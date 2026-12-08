#!/bin/sh
# Native seed for Macs with no Python. Only the signed installer is executed.
set -eu
umask 077
base=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd -P)
consent=no
for arg do
 case "$arg" in
  --consent-install) consent=yes ;;
  --inspect) printf '%s\n' '{"state":"bootstrap_required","changes_made":false,"provider_calls":0,"monitoring_started":false}'; exit 0 ;;
 esac
done
[ "$consent" = yes ] || { printf '%s\n' 'Setup needs --consent-install. Nothing changed.' >&2; exit 2; }
[ "$(/usr/bin/uname -m)" = arm64 ] && [ "$(/usr/bin/sw_vers -productVersion | /usr/bin/cut -d. -f1)" -ge 14 ] || exit 2
root="$HOME/Library/Application Support/Compair/agent-bootstrap-seed-v1"
app="$HOME/Applications/Intention Ally.app"
if [ ! -d "$app" ] && [ -d '/Applications/Intention Ally.app' ]; then app='/Applications/Intention Ally.app'; fi
for location in "$HOME/Library" "$HOME/Library/Application Support" "$HOME/Library/Application Support/Compair" "$root" "$HOME/Applications" "$app"; do
 [ ! -L "$location" ] || { printf '%s\n' 'Setup path is a link; choose a physical installation.' >&2; exit 2; }
done
/bin/mkdir -p "$root" "$HOME/Applications"
# mkdir is the lock: an interrupted seed stays visible rather than admitting a
# duplicate installer. The installed-Python path in START.sh handles re-entry
# after successful installation, even if this process was interrupted later.
/bin/mkdir "$root/running" 2>/dev/null || { printf '%s\n' 'An earlier native setup needs inspection. Its files were preserved.' >&2; exit 2; }
trap '/bin/rmdir "$root/running" 2>/dev/null || true' EXIT
if [ ! -d "$app" ]; then
 if [ ! -f "$root/RELEASE.json" ]; then
  [ ! -e "$root/RELEASE.json.partial" ] && [ ! -L "$root/RELEASE.json.partial" ] || { printf '%s\n' 'Earlier manifest download preserved. Inspect it before resuming; no replacement download started.' >&2; exit 2; }
  /usr/bin/curl -q --fail --silent --show-error --proto '=https' --user-agent 'Intention-Ally-Bootstrap/1' --header 'Accept-Encoding: identity' --max-time 60 --max-filesize 262144 'https://www.compair.sh/agent-setup.json' -o "$root/RELEASE.json.partial"
  /bin/mv "$root/RELEASE.json.partial" "$root/RELEASE.json"
 fi
 read_field() { /usr/bin/plutil -extract "$1" raw -o - "$root/RELEASE.json"; }
 [ "$(read_field contract)" = compair.public-agent-setup.v1 ] || exit 2
 url=$(read_field desktop_installers.macos-arm64.url)
 pin=$(read_field desktop_installers.macos-arm64.sha256)
 bytes=$(read_field desktop_installers.macos-arm64.bytes)
 case "$pin" in *[!a-f0-9]*|'') exit 2;; esac
 [ "${#pin}" = 64 ] || exit 2
 case "$bytes" in *[!0-9]*|'') exit 2;; esac
 [ "$bytes" -gt 0 ] && [ "$bytes" -le 67108864 ] || exit 2
 [ "$url" = "https://downloads.compair.sh/compair-agent/setup/sha256/$pin/Compair-Agent-Alpha-Setup-macos-arm64.zip" ] || exit 2
 free=$(/bin/df -k "$root" | /usr/bin/awk 'END {print $4}')
 [ "$free" -ge 2400000 ] || { printf '%s\n' 'Free at least 2.3 GiB before installation.' >&2; exit 2; }
 archive="$root/$pin.zip"
 if [ ! -f "$archive" ]; then
  [ ! -e "$archive.partial" ] && [ ! -L "$archive.partial" ] || { printf '%s\n' 'Earlier installer download preserved. Inspect it before resuming; no replacement download started.' >&2; exit 2; }
  /usr/bin/curl -q --fail --silent --show-error --proto '=https' --user-agent 'Intention-Ally-Bootstrap/1' --header 'Accept-Encoding: identity' --max-time 180 --max-filesize "$bytes" "$url" -o "$archive.partial"
  /bin/mv "$archive.partial" "$archive"
 fi
 [ "$(/usr/bin/stat -f%z "$archive")" = "$bytes" ] || exit 2
 actual=$(/usr/bin/shasum -a 256 "$archive"); actual=${actual%% *}
 [ "$actual" = "$pin" ] || exit 2
 # This is a hash-pinned first-party release. Bound expansion and reject path
 # traversal before ditto restores Apple's ticket metadata.
 /usr/bin/unzip -Z1 "$archive" | /usr/bin/awk '
 /^\// || /\\/ || /(^|\/)\.\.(\/|$)/ {bad=1}
 !/^Intention Ally.app(\/|$)/ && !/^__MACOSX(\/|$)/ {bad=1}
 END {exit bad}'
 total=$(/usr/bin/unzip -l "$archive" | /usr/bin/awk 'END {print $1}')
 [ "$total" -le 150000000 ] || exit 2
 [ ! -e "$root/expanded" ] || { printf '%s\n' 'Earlier extraction preserved; resume with its verified app.' >&2; exit 2; }
 /usr/bin/ditto -x -k "$archive" "$root/expanded"
 staged="$root/expanded/Intention Ally.app"
 /usr/bin/codesign --verify --deep --strict -R '=anchor apple generic and certificate leaf[subject.OU] = "NSFQHQVAW9"' "$staged"
 /usr/sbin/spctl --assess --type execute "$staged"
 /bin/mv "$staged" "$app"
fi
/usr/bin/codesign --verify --deep --strict -R '=anchor apple generic and certificate leaf[subject.OU] = "NSFQHQVAW9"' "$app"
/usr/sbin/spctl --assess --type execute "$app"
executable="$app/Contents/MacOS/CompairSetup"
"$executable" --check
recipe="$app/Contents/Resources/recipe/RECIPE.json"
recipe_pin=$(/usr/bin/shasum -a 256 "$recipe"); recipe_pin=${recipe_pin%% *}; short=$(printf '%.12s' "$recipe_pin")
parent="$HOME/Library/Application Support/Compair"
prefix="$parent/alpha-a44-$short"
prepared="$parent/setup-$short"
if [ ! -f "$prefix/INSTALLATION.json" ]; then
 [ ! -e "$prefix" ] || { printf '%s\n' 'Incomplete installation preserved. No replacement started.' >&2; exit 2; }
 if [ ! -f "$prepared/ASSEMBLY.json" ]; then
  [ ! -e "$prepared" ] || { printf '%s\n' 'Incomplete preparation preserved. No replacement started.' >&2; exit 2; }
  "$executable" --download-to "$prepared"
 fi
 "$executable" --install-prepared "$prepared" "$prefix"
fi
/bin/rmdir "$root/running"
trap - EXIT
exec "$prefix/runtime/python/bin/python3.14" -B "$base/scripts/bootstrap.py" "$@"
