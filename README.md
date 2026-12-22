<p align="center"><img src="docs/icon.png" width="128" alt="Cowdrey One icon"></p>

<h1 align="center">Cowdrey One</h1>
<p align="center"><b>Every app, one place.</b><br>
All of Bradley Cowdrey’s free apps, with the right download for the device you’re on: iPhone and iPad, Android, Mac or the web.<br>
Made by <a href="https://bradcowdrey.com">Bradley Cowdrey · bradcowdrey.com</a></p>

<p align="center">
  <img src="docs/iphone-discover.png" width="250" alt="Cowdrey One on iPhone in dark mode: Discover, with Bearings featured on its own blue sky with a compass, and the floating tab bar.">
  &nbsp;
  <img src="docs/iphone-app.png" width="250" alt="Bearings’ page in Cowdrey One: its compass on the sky, Get and Share buttons, the version, price and platforms, and What’s New from its GitHub release.">
  &nbsp;
  <img src="docs/iphone-library.png" width="250" alt="The Library on iPhone: 1 of 6 apps, Two Degrees on this iPhone with a check, and the apps not yet on it with Get buttons.">
</p>
<p align="center"><img src="docs/mac-discover.png" width="780" alt="Cowdrey One on a Mac in dark mode: a sidebar with Discover, Library and Get on Your Phone and every app, featured cards for Bearings, Two Degrees and Meridian with live world clocks, and the set-up card showing 2 of 6 apps."></p>

---

**Free and open source** under the [MIT License](LICENSE), © 2026 Bradley Cowdrey, like every app it lists (Bearings,
Two Above, Meridian, Cowdrey.MD, Cowdrey.PDF and Golden Hour), each in its own repository.

## What it does

- **Discover:** each app on a card of its own with a Get button. Every app's card shows its first App Store
  screenshot, as the App Store does (an app without any would show a drawn glimpse instead).
- **The right download, automatically.** Cowdrey One sees whether it’s on an iPhone or iPad, an Android phone, a
  Mac or another computer, and every Get button goes to the right place: the App Store, TestFlight, the Mac App
  Store, a signed `.dmg`, an APK, or the web app when there isn’t a version for that device. Settings can show the
  downloads for another device instead.
- **Get Every App:** one button gets every app, as far as each platform allows (in the Mac and Android apps, a ring
  counts how many are installed):

  | | In a browser | In the Cowdrey One app |
  |---|---|---|
  | **Mac** | **Download All**: every `.dmg` at once, to drag into Applications | **Install All**: downloads each app, checks it’s signed by Bradley Cowdrey’s Apple team, and puts it in Applications. One click. |
  | **Android** | **Download All**: every APK at once, to open and install | **Install All**: hands each APK to Android, which asks “Install?” once per app. Updates to apps it installed go ahead without asking (Android 12 and later). |
  | **iPhone and iPad** | One tap per app: each opens the App Store | **Get All**: each app’s App Store page opens inside Cowdrey One in turn; tap Get, then Done. iOS never lets one app install another. |
  | **Mac App Store version** | | **Get All**: each app on the Mac App Store opens there in turn; click Get, then come back for the next. An app that isn’t on the Mac App Store opens on the web (**Open on the web**). It never downloads or installs an app, offers a `.dmg`, counts installed apps or checks for updates (no Updates · Check row). |

  The Mac and Android apps also see which apps are really installed, and their versions, and offer **Open**.
- **Only what’s really installed.** Cowdrey One never marks an app as installed because Get was tapped: opening the
  App Store or starting a download doesn’t mean the app was installed. The Mac and Android apps see every app. iOS
  doesn’t let one app see which others are installed, so the iPhone app can only ask whether an app’s own link (its
  URL scheme, `scheme` in `catalog.js`) opens: today that’s Two Above (`twodegrees://`). An app that adds a URL
  scheme, with it in `catalog.js`, is seen too. A browser sees none, so it shows Get for every app.
- **Library:** the apps Cowdrey One sees on this device, with Open; the rest, with Get; and, in the Mac and Android
  apps, **updates** for downloads (`.dmg` and APK) when a newer release appears on the app’s GitHub repository. The
  App Store keeps its own apps up to date.
- **Each app’s page,** as in the App Store: its App Store screenshots in a row you swipe; version, price,
  platforms, category, privacy and developer; What’s New from the latest GitHub release (the words about the app,
  without the download tables, links and checksums); About and features; Get It On with every platform and requirement; and links to
  the product page, the source, issues and the Terms.
- **Get on Your Phone / Share:** a QR code to open Cowdrey One on a phone (on a Mac, “point your phone’s camera
  here”), Share and Copy Link, and how to keep Cowdrey One on the Home Screen, the Dock or the desktop.
- **The App Store versions** (the iPhone and iPad app, the Mac App Store version) show no TestFlight or beta
  (guideline 2.2), link What’s New to each app’s `CHANGELOG.md` rather than its GitHub release (which lists the `.dmg`
  and APK), and leave out “Every app on GitHub”. Their QR code and Share link open Cowdrey One’s App Store page once
  `hubDownloads.appstore` is set in `catalog.js`; until then, the web app with `?store=apple`, which then offers no
  `.dmg`, APK or TestFlight link for the rest of the visit. The web app without it, the Mac app from GitHub and the
  Android apps are unchanged.
- **Apple’s look in bradcowdrey.com’s colours:** cream, ink and clay, Fraunces for titles, the system font for
  everything else; a floating tab bar on phones and a sidebar on the Mac; sheets that slide up and pull down;
  light and dark, following the system or chosen in Settings.
- **Private:** no account, no ads, no analytics. What it sees installed stays on this device. The one request
  Cowdrey One makes itself is to GitHub’s public releases API, at most every six hours, for versions.
- First launch asks to agree to the [Terms of Use and Privacy](https://bradcowdrey.com/legal), as every app does.

## How it’s built

One web app in `web/`, with no build step and no dependencies at run time:

| Path | What it is |
|---|---|
| `web/catalog.js` | **The list of apps.** Add or change an app here; nothing else needs editing. |
| `web/index.html`, `app.css`, `app.js` | The interface: Discover, Library, Share, app pages, Get Every App. |
| `web/manifest.webmanifest`, `sw.js` | Install to the Home Screen, Dock or desktop, and open offline. |
| `web/apps/*.png` | Each app’s icon, cropped from its repository. |
| `web/apps/shots/*.webp` | Each app’s iPhone App Store screenshots, 600 px wide, copied from its repository: Cowdrey.PDF, Cowdrey.MD and Golden Hour `docs/app-store`, Two Above the `appstore-screenshots` branch and Meridian and Bearings the `ci-appstore` branch their App Store workflows write. |
| `tests/sync-app-shots.py` | Refreshes those copies from each app’s repository (`npm run shots`), so Cowdrey One shows each app’s current pictures. Run it when an app remakes its App Store pictures, then `npm run screens` and `npm test`. |
| `web/fonts/fraunces.woff2`, `web/vendor/qrcode.js` | Fraunces (SIL Open Font License) and qrcode-generator (MIT). |
| `desktop/` | The **Tauri 2** shell that wraps `web/` as the Mac, iPhone, iPad and Android app, as for Cowdrey.MD and Cowdrey.PDF. |
| `desktop/src-tauri/src/mac.rs`, `src/mac/install.rs` | The Mac side: finds installed apps and versions and opens them; `install.rs` installs a `.dmg` with one click (not in the Mac App Store version). |
| `desktop/src-tauri/plugins/installer` | The iPhone and Android installer: Android’s package installer (Kotlin) and the App Store page inside the app (Swift). |
| `design/icon.svg` | The icon’s source: the family’s “C” with ONE, set exactly as Cowdrey.MD and Cowdrey.PDF set MD and PDF, in clay. |
| `tests/e2e.cjs` | Catalog checks and end-to-end tests as an iPhone, an Android phone and a Mac, in Chromium. |
| `tests/app-store-screens.mjs` | Cowdrey One’s App Store screenshots (`npm run screens`): the real app on iPhone, iPad and Mac in dark mode, five of each, in `docs/app-store`. |
| `design/app-store/` | The Cowdrey family’s App Store screenshot standard: the master template every app copies, its fonts and [the rules](design/app-store/README.md). |

### Add an app

Copy an entry in `web/catalog.js`, change it, and add its icon as `web/apps/<id>.png` (256 × 256, square, no
rounded corners: Cowdrey One rounds them). For its iPhone App Store screenshots, add where they are to
`tests/sync-app-shots.py`, run `npm run shots` (it writes `web/apps/shots/<id>-1.webp`, `-2.webp` and so on, 600 px
wide) and set `shots` to how many there are. Each platform lists its ways to get the app, best first
(`appstore`, `testflight`, `macappstore`, `dmg`, `apk`, `web`). `npm test` checks every entry.

### Run it

```bash
npm start
```

Then open http://localhost:8080. The tests:

```bash
npm ci && npx playwright install chromium && npm test
```

## Getting it to people

| | How | Status |
|---|---|---|
| **Web, and installed from the browser** | `pages.yml` publishes `web/` to https://bradleycowdrey.github.io/cowdrey-one/ (the QR code’s address, `hubUrl` in `catalog.js`). From there it installs like an app: Safari’s Share → Add to Home Screen on iPhone and iPad, Install app on Android, File → Add to Dock on the Mac. | Works once Pages publishes from Actions: Settings → Pages → Source: **GitHub Actions** (the workflow’s own token can’t turn Pages on). |
| **Mac** | `mac-app.yml` builds a universal `.dmg`, signed and notarized with the same six Developer ID secrets as the other apps. A Mac App Store build is made with `STORE=appstore node build.mjs`, then `npx tauri build --features appstore --config src-tauri/tauri.appstore.conf.json` (no workflow builds it yet). Like the iPhone and iPad app, it names and shows no other platform, browser or system (App Review guideline 2.3.10), and it never downloads or installs another app (2.4.5, 2.5.2): Get opens the app’s Mac App Store page, or its web version. The `appstore` feature leaves the installer out of the app (`src/mac/install.rs` and the installer plugin are never registered), its capability (`capabilities/appstore.json`) has no installer permission, and it is sandboxed with outgoing connections only (`Entitlements.appstore.plist`). A future Mac App Store workflow must keep all three, sign with an Apple Distribution certificate and a Mac App Store provisioning profile, and package the `.app` (bundle target `app`, not `dmg`) with `productbuild`. | Needs the secrets added to this repository. |
| **iPhone and iPad** | `ios-app.yml` builds, signs and uploads to TestFlight with the App Store Connect API key, as for Cowdrey.PDF; it registers the bundle ID `com.bradcowdrey.cowdreyone` if needed. Then `testflight-public.yml` adds the build to the “Public” tester group, sends it to beta App Review and prints the public TestFlight link. | Needs the key secrets, and an App Store Connect app record (Apps, +, New App: Cowdrey One, bundle ID `com.bradcowdrey.cowdreyone`, SKU `cowdrey-one`). Listing and review notes: `docs/app-store/listing.json`; screenshots (iPhone 6.9", iPad 13" and Mac): `docs/app-store/*.png`, from `npm run screens` on the [family standard](design/app-store/README.md). |
| **Android** | `android-app.yml` builds the APK, signed with the upload key secrets, for the GitHub release. | Needs the keystore secrets. |
| **Google Play** | The same workflow builds the Google Play version as an App Bundle (`STORE=play`): each app comes from its Google Play page, with no APKs and no Install All. Runs started by hand on `main` send it to the closed test; `play-listing.yml` sends the store listing in `docs/play`. | Closed test, coming soon. Needs `PLAY_SERVICE_ACCOUNT_JSON` and the keystore secrets; Play Console steps and App content answers in [docs/play/README.md](docs/play/README.md). |

The GitHub releases are public, and `hubDownloads` in `catalog.js` lists Cowdrey One’s own downloads for the Share
screen: the public TestFlight link and the latest release’s APK now (in the Google Play version, its Play page
instead of the APK); the `.dmg` once it’s signed and notarized.

Secrets, as in the other repositories (Settings → Secrets and variables → Actions): `DEVELOPER_ID_P12`,
`DEVELOPER_ID_P12_PASSWORD`, `CODESIGN_IDENTITY`, `NOTARY_APPLE_ID`, `NOTARY_PASSWORD`, `NOTARY_TEAM_ID`;
`APP_STORE_CONNECT_API_KEY`, `APP_STORE_CONNECT_KEY_ID`, `APP_STORE_CONNECT_ISSUER_ID`; `ANDROID_KEYSTORE` (the
upload keystore as base64: `base64 -i ~/cowdrey-upload.jks | pbcopy`; `ANDROID_KEYSTORE_B64`, Bearings' name, works
too), `ANDROID_KEYSTORE_PASSWORD` and `ANDROID_KEY_ALIAS`, plus `ANDROID_KEY_PASSWORD` only if the key's password
differs from the keystore's.

## Before the first release

- **Mac App Store build: native app detection.** The Mac App Store version is sandboxed, and `src/mac.rs` still
  finds and opens apps the way the `.dmg` version does: it runs `/usr/bin/plutil` on each app’s `Info.plist`,
  `/usr/bin/open -b` to open one, and reads `$HOME` for `~/Applications`. In the sandbox `$HOME` is the app’s
  container (`~/Library/Containers/com.bradcowdrey.cowdreyone/Data`), so `~/Applications` is never found, and
  launching command-line tools from a sandboxed app is something App Review questions. Before the Mac App Store
  build is submitted, the `appstore` build should use native APIs instead (not done here, since it can only be
  compiled and tried on a Mac): `NSWorkspace.shared.urlForApplication(withBundleIdentifier:)` to find each app by its
  bundle ID wherever it is (no folder scan), `NSBundle(url:).infoDictionary["CFBundleShortVersionString"]` for its
  version, `NSWorkspace.shared.openApplication(at:configuration:)` to open it, and, if a home folder is still needed,
  the real one from `getpwuid(getuid())->pw_dir`, not `$HOME` (for example with the `objc2-app-kit` and
  `objc2-foundation` crates, behind `#[cfg(feature = "appstore")]`). All of these work in the sandbox with no
  extra entitlement.

- **Terms:** add Cowdrey One to `TERMS.md` in cowdrey-md (Sections 6, 15 and 25), like the other apps; its code is
  under the MIT License like theirs. Then sync the copy here.
- **App Review:** an iPhone app that mostly links to other apps can be turned down under Guideline 4.2 (minimum
  functionality). The web app, installed from Safari, needs no review. The iPhone app leaves Android out of its
  screens, as App Review asks.
- **Google Play:** Play doesn’t allow an app to install other apps, so the Android app with Install All is for
  direct download (an APK), like the other apps’ Android versions. The Google Play version, a separate build of
  the same app, links to each app’s Play page instead ([docs/play/README.md](docs/play/README.md)).
- **Version:** one number in `desktop/src-tauri/tauri.conf.json`, `Cargo.toml`, `desktop/package.json` and
  `VERSION` in `web/app.js` (the build stops if they differ), with an entry in [CHANGELOG.md](CHANGELOG.md).
