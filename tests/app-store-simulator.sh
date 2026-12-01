#!/usr/bin/env bash
# Cowdrey One's iPhone and iPad App Store captures: the real app in the iOS Simulator, with iOS's own status bar.
#
# For each device (iPhone 6.9": the newest iPhone Pro Max; iPad 13": the newest 13-inch iPad Pro) this makes a fresh
# Simulator on the newest iOS, sets dark mode and the status bar Apple's own screenshots use (9:41, full signal,
# Wi-Fi, a full battery), installs the app, then launches it once per screen with COWDREY_STORE_SCREEN set
# (desktop/src-tauri/src/lib.rs, web/app.js) and takes the Simulator's screenshot. The pictures are framed afterwards
# by tests/app-store-screens.mjs --native=iphone,ipad, which draws no status bar of its own.
#
# A small stand-in app with Two Degrees' link (twodegrees://) is installed beside it, so iOS answers that Two Degrees
# is on the device, as for a person who has it: that is the only app an iPhone app can see (catalog.js, its scheme).
#
# Usage (macOS with Xcode): tests/app-store-simulator.sh "<path to Cowdrey One.app built for the Simulator>" <captures dir>
# Needs: xcrun simctl, jq, PlistBuddy, codesign. Nothing is signed for a device and nothing leaves the machine.
set -euo pipefail

APP=$1
OUT=$2
BUNDLE=com.bradcowdrey.cowdreyone
SCREENS=(discover app library get share)
mkdir -p "$OUT"

# 9:41 on today's date, in this Mac's time zone, which the Simulator shares; web/app.js reads the same 9:41.
# simctl takes an ISO date in UTC ("Z"), and shows it in the device's time zone.
NINE41=$(date -u -r "$(date -j -f '%Y-%m-%d %H:%M:%S' "$(date +%Y-%m-%d) 09:41:00" +%s)" +%Y-%m-%dT%H:%M:%SZ)
echo "Status bar time: $NINE41 (9:41 here)"

RUNTIMES=$(xcrun simctl list runtimes -j)
RUNTIME=$(jq -r '[.runtimes[] | select(.platform == "iOS" and .isAvailable)] | sort_by(.version | split(".") | map(tonumber)) | last' <<<"$RUNTIMES")
[ "$RUNTIME" != null ] || { echo "No iOS Simulator runtime on this Mac"; exit 1; }
echo "iOS Simulator: $(jq -r .name <<<"$RUNTIME")"
# The newest device type of this runtime whose name matches: "iPhone 17 Pro Max", "iPad Pro 13-inch (M5)".
newest() {
  jq -r --arg re "$1" '[.supportedDeviceTypes[] | select(.name | test($re))]
    | sort_by(.name | [scan("[0-9]+")] | map(tonumber)) | last | .identifier // empty' <<<"$RUNTIME"
}

# The stand-in for Two Degrees: a copy of the app under another bundle ID that opens twodegrees:// links. Never launched.
STUB=$(mktemp -d)/TwoDegreesLink.app
cp -R "$APP" "$STUB"
PL="$STUB/Info.plist"
/usr/libexec/PlistBuddy -c "Set :CFBundleIdentifier com.bradcowdrey.store-capture.twodegrees-link" "$PL"
/usr/libexec/PlistBuddy -c "Set :CFBundleDisplayName Two Degrees" "$PL" 2>/dev/null || /usr/libexec/PlistBuddy -c "Add :CFBundleDisplayName string Two Degrees" "$PL"
/usr/libexec/PlistBuddy -c "Delete :CFBundleURLTypes" "$PL" 2>/dev/null || true
/usr/libexec/PlistBuddy -c "Add :CFBundleURLTypes array" -c "Add :CFBundleURLTypes:0 dict" \
  -c "Add :CFBundleURLTypes:0:CFBundleURLSchemes array" -c "Add :CFBundleURLTypes:0:CFBundleURLSchemes:0 string twodegrees" "$PL"
# Simulator apps need only an ad hoc signature (no certificate, no team).
codesign --force --sign - --timestamp=none "$STUB"
codesign --force --sign - --timestamp=none "$APP"

shoot() {   # shoot <iphone|ipad> <device type identifier>
  local kind=$1 type=$2 udid
  udid=$(xcrun simctl create "Store $kind" "$type" "$(jq -r .identifier <<<"$RUNTIME")")
  echo "$kind: $(jq -r --arg t "$type" '.supportedDeviceTypes[] | select(.identifier == $t) | .name' <<<"$RUNTIME") ($udid)"
  xcrun simctl boot "$udid"
  xcrun simctl bootstatus "$udid" -b >/dev/null
  xcrun simctl ui "$udid" appearance dark
  xcrun simctl install "$udid" "$STUB"
  xcrun simctl install "$udid" "$APP"
  # One launch to settle: WebKit's first start, and the app's check of GitHub for each app's latest version.
  SIMCTL_CHILD_COWDREY_STORE_SCREEN=discover xcrun simctl launch "$udid" "$BUNDLE" >/dev/null
  sleep 20
  xcrun simctl terminate "$udid" "$BUNDLE" || true
  for s in "${SCREENS[@]}"; do
    # Set before every picture: iOS can drop the override when an app starts.
    xcrun simctl status_bar "$udid" override --time "$NINE41" --dataNetwork wifi --wifiMode active --wifiBars 3 \
      --cellularMode active --cellularBars 4 --operatorName '' --batteryState discharging --batteryLevel 100 \
      || xcrun simctl status_bar "$udid" override --time 9:41 --dataNetwork wifi --wifiMode active --wifiBars 3 \
      --cellularMode active --cellularBars 4 --operatorName '' --batteryState discharging --batteryLevel 100
    # A screen WebKit hasn't painted yet is black but for the status bar, and compresses to almost nothing: then
    # the app is started again and given longer.
    local try size
    for try in 1 2 3; do
      SIMCTL_CHILD_COWDREY_STORE_SCREEN=$s xcrun simctl launch "$udid" "$BUNDLE" >/dev/null
      sleep $((9 * try))
      xcrun simctl io "$udid" screenshot --type=png "$OUT/$kind-$s.png"
      xcrun simctl terminate "$udid" "$BUNDLE" || true
      sleep 1
      size=$(stat -f %z "$OUT/$kind-$s.png")
      [ "$size" -gt 250000 ] && break
      echo "$kind $s: the screen was still blank ($size bytes); again"
    done
    [ "$size" -gt 250000 ] || { echo "$kind $s: the app never drew the screen"; exit 1; }
    echo "captured $OUT/$kind-$s.png ($size bytes)"
  done
  xcrun simctl shutdown "$udid" || true
  xcrun simctl delete "$udid" || true
}

PHONE=$(newest '^iPhone [0-9]+ Pro Max$')
PAD=$(newest '^iPad Pro 13-inch [(]M[0-9]+[)]')
[ -n "$PHONE" ] || { echo "No iPhone Pro Max Simulator for this runtime"; exit 1; }
[ -n "$PAD" ] || { echo "No 13-inch iPad Pro Simulator for this runtime. It has:"; jq -r '.supportedDeviceTypes[].name' <<<"$RUNTIME"; exit 1; }
shoot iphone "$PHONE"
shoot ipad "$PAD"
