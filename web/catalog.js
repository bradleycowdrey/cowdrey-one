/* The apps Cowdrey One offers. To add an app, copy one entry and change it; nothing else needs editing.
   - version: the latest release when this file was last edited. The app also checks GitHub releases
     (repo) for anything newer, so this only needs bumping for apps without GitHub releases.
   - sky: the gradient behind the app's card and page, from its icon (top, bottom).
   - foot: optional. The colour the foot of the app's card fades into, behind its name and Get button; left out, it
     is the bottom of its sky. Give the darker one when the sky ends light (Golden Hour's ends in a sunset).
   - shots: how many of the app's App Store screenshots are in apps/shots (<id>-1.webp, <id>-2.webp, …), in the
     App Store's order: its card in Discover shows the first, and its page shows them all, as the App Store does.
     Leave it out for an app that isn't on the App Store: its card and page show the drawn glimpse instead.
   - platforms: each has a requirement line and its ways to get the app, best first. kind is one of
     appstore, testflight, macappstore, dmg, apk, web. Leave a platform out if the app isn't on it.
   - status: optional label on the card, e.g. "New" or "Preview".
   - bundle and macApp: how the Mac and Android apps of Cowdrey One find the app on the device (its Android package
     and Mac bundle ID, and its name in Applications). A new Android app also goes in the <queries> list of
     desktop/src-tauri/plugins/installer/android/src/main/AndroidManifest.xml. The Google Play version of the
     Android app offers each Android app's Google Play page (play.google.com/store/apps/details?id=<bundle>)
     instead of its APK.
   The apps appear in this order everywhere: keep it the same as the software section of bradcowdrey.com. */
window.CATALOG = {
  // Where Cowdrey One lives on the web: the QR code and Share link go here. pages.yml publishes web/ to it.
  hubUrl: 'https://bradleycowdrey.github.io/cowdrey-one/',
  // Cowdrey One's own code, on GitHub (MIT License, like every app it lists).
  hubRepo: 'bradleycowdrey/cowdrey-one',
  // Where to get Cowdrey One itself; the Share screen offers these. Its GitHub releases are public, but a Mac .dmg
  // is only linked here once it's signed and notarized (Developer ID secrets). The APK is signed with the upload key.
  // play: Cowdrey One's Google Play page, which the Google Play version's Share screen offers instead of the APK.
  // appstore: Cowdrey One's own App Store page, once it's live. The App Store versions (and the web app behind their
  // ?store=apple link) offer it instead of TestFlight, and their QR code opens it; until then they offer no iPhone
  // link, and the QR code opens the web app with ?store=apple, which offers no downloads.
  hubDownloads: { ios: 'https://testflight.apple.com/join/vsv37k36', android: 'https://github.com/bradleycowdrey/cowdrey-one/releases/latest/download/CowdreyOne.apk', mac: '',
    play: 'https://play.google.com/store/apps/details?id=com.bradcowdrey.cowdreyone', appstore: '' },
  termsUrl: 'https://bradcowdrey.com/legal',
  // The terms' month (bradcowdrey.com/legal, "Last updated"). Change it when the terms change: every version of
  // Cowdrey One then asks once to agree to them again, the web version as soon as it is live.
  termsVersion: '2026-12',
  developer: { name: 'Bradley Cowdrey', url: 'https://bradcowdrey.com', github: 'https://github.com/bradleycowdrey' },

  apps: [
    {
      id: 'cowdrey-pdf',
      bundle: 'com.bradcowdrey.cowdreypdf',      // Android package and Mac bundle ID
      macApp: 'Cowdrey.PDF.app',
      name: 'Cowdrey.PDF',
      subtitle: 'Edit, comment, organize and protect PDFs',
      headline: 'Sign it. Fill\u00a0it. Fix\u00a0it.',   // no-break spaces keep "Fill it." and "Fix it." together
      category: 'Documents',
      version: '1.0.0',
      repo: 'bradleycowdrey/cowdrey-pdf',
      page: 'https://bradcowdrey.com/cowdrey-pdf',
      sky: ['#B0234F', '#5E0A28'],
      shots: 6,
      about: 'Read, mark up, sign, fill forms and rearrange pages, with nothing leaving your device. Edit text and pictures in place, OCR, redact and compress.',
      features: [
        'Click a line to retype it in its own font and colour',
        'Highlight, draw, sticky notes and signatures',
        'Fill forms; rotate, reorder, insert and extract pages',
        'Open password-protected PDFs; passwords are never stored',
        'Every PDF you open is kept on this device, with its mark-up',
      ],
      platforms: {
        ios: { req: 'iOS 15 or later', get: [
          { kind: 'appstore', url: 'https://apps.apple.com/app/id6834950576' },
          { kind: 'testflight', url: 'https://testflight.apple.com/join/tr4eD534' } ] },
        mac: { req: 'macOS 10.15 or later', get: [
          { kind: 'dmg', url: 'https://github.com/bradleycowdrey/cowdrey-pdf/releases/latest/download/Cowdrey.PDF.dmg' } ] },
        web: { req: 'Any modern browser', get: [ { kind: 'web', url: 'https://bradcowdrey.com/cowdrey-pdf/app' } ] },
      },
      soon: { android: 'Coming soon' },
    },
    {
      id: 'cowdrey-md',
      bundle: 'com.bradcowdrey.cowdreymd',      // Android package and Mac bundle ID
      macApp: 'Cowdrey.MD.app',
      name: 'Cowdrey.MD',
      subtitle: 'Markdown that feels like Docs and Word',
      headline: 'Write in Markdown. Read a page.',
      category: 'Writing',
      version: '2.0.2',
      repo: 'bradleycowdrey/cowdrey-md',
      page: 'https://bradcowdrey.com/cowdrey-md',
      sky: ['#4B70E6', '#1E3BA6'],
      shots: 6,
      about: 'Write Markdown on the left and see a printable page on the right, with a ribbon toolbar, live preview, math, diagrams, callouts and tables. Files stay where they are.',
      features: [
        'Side-by-side writing with a paper page, or read and tap Edit on a phone',
        'PDF and Word export on every platform',
        'A sync folder, such as iCloud Drive, for every device',
        'Search, folders, pins and 90 days of version history',
        'Your default Markdown app on Mac, iPhone, iPad and Android',
      ],
      platforms: {
        ios: { req: 'iOS 15 or later', get: [
          { kind: 'appstore', url: 'https://apps.apple.com/app/id6826704085' },
          { kind: 'testflight', url: 'https://testflight.apple.com/join/bDgfhxge' } ] },
        android: { req: 'Android 8.0 or later', get: [
          { kind: 'apk', url: 'https://github.com/bradleycowdrey/cowdrey-md/releases/latest/download/Cowdrey.MD.apk' } ] },
        mac: { req: 'macOS 10.15 or later', get: [
          { kind: 'dmg', url: 'https://github.com/bradleycowdrey/cowdrey-md/releases/latest/download/Cowdrey.MD.dmg' } ] },
        web: { req: 'Any modern browser', get: [ { kind: 'web', url: 'https://bradcowdrey.com/cowdrey-md/app' } ] },
      },
    },
    {
      id: 'meridian',
      bundle: 'com.bradcowdrey.meridian',      // Android package and Mac bundle ID
      macApp: 'Meridian.app',
      name: 'Meridian',
      subtitle: 'A world clock and time-zone planner',
      headline: 'Every time zone at a glance.',
      category: 'Productivity',
      version: '2.1.4',
      repo: 'bradleycowdrey/meridian',
      page: 'https://bradcowdrey.com/meridian',
      sky: ['#4A7DB8', '#16243A'],
      shots: 5,
      about: 'Each city on a photo of its skyline, by day or by night there, with its time, a status (Working, Off hours, Weekend or the holiday’s name) and hour tiles that make working hours stand out.',
      features: [
        'Find a Time: see when everyone is working, then send the invite',
        'People and groups: a card for a colleague in their city',
        'Public holidays count as days off, by name, in every country',
        '34,000 cities, offline',
        'Clock-change notices two weeks ahead',
      ],
      platforms: {
        ios: { req: 'iOS 17 or later · iPhone', get: [
          { kind: 'appstore', url: 'https://apps.apple.com/app/id6826713540' } ] },
        android: { req: 'Android 8.0 or later', get: [
          { kind: 'apk', url: 'https://github.com/bradleycowdrey/meridian/raw/ci-android/Meridian-debug.apk' } ] },
        mac: { req: 'macOS 14 or later', get: [
          { kind: 'dmg', url: 'https://github.com/bradleycowdrey/meridian/releases/latest/download/Meridian.dmg' } ] },
        web: { req: 'Any modern browser', get: [ { kind: 'web', url: 'https://bradcowdrey.com/meridian' } ] },
      },
    },
    {
      id: 'two-degrees',
      bundle: 'com.bradcowdrey.twodegrees',      // Android package and Mac bundle ID
      macApp: 'TwoDegrees.app',
      scheme: 'twodegrees',      // its link (URL scheme): lets the iPhone app see whether Two Degrees is installed
      name: 'Two Degrees',
      subtitle: 'The weather in °F and °C at once',
      headline: 'Two scales. One forecast.',
      category: 'Weather',
      version: '2.3.5',
      repo: 'bradleycowdrey/two-degrees',
      page: 'https://bradcowdrey.com/two-degrees',
      sky: ['#72AAE9', '#204294'],
      shots: 5,
      about: 'Every temperature twice, °F and °C side by side, so nobody has to do the math. Each city on its own sky, with widgets on every platform.',
      features: [
        '°F and °C side by side, everywhere: pick which one is large',
        'The next 2 hours of rain, the next 24 hours and 10 days',
        'Twelve detail tiles, from feels like and wind to air quality and the moon',
        'A rain map for the last two hours',
        'Widgets for iPhone, iPad, Mac and Android',
      ],
      platforms: {
        ios: { req: 'iOS 17 or later', get: [
          { kind: 'appstore', url: 'https://apps.apple.com/app/id6826694344' } ] },
        android: { req: 'Android 8.0 or later', get: [
          { kind: 'apk', url: 'https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.apk' } ] },
        mac: { req: 'macOS 14 or later', get: [
          { kind: 'macappstore', url: 'https://apps.apple.com/app/id6826694344?platform=mac' },
          { kind: 'dmg', url: 'https://github.com/bradleycowdrey/two-degrees/releases/latest/download/TwoDegrees.dmg' } ] },
        web: { req: 'Any modern browser', get: [ { kind: 'web', url: 'https://bradcowdrey.com/two-degrees/app' } ] },
      },
    },
    {
      id: 'bearings',
      bundle: 'com.bradcowdrey.bearings',      // Android package and Mac bundle ID
      macApp: 'Bearings.app',
      name: 'Bearings',
      subtitle: 'Compass, place, elevation, sun and moon',
      headline: 'Get your bearings.',
      category: 'Navigation',
      status: 'New',
      version: '2.4.0',
      repo: 'bradleycowdrey/bearings',
      page: 'https://bradcowdrey.com/bearings',
      sky: ['#3D74B0', '#14243B'],
      shots: 6,
      about: 'The compass, where you are, the time, your coordinates and elevation, the sun and moon, and a map, on one screen. Free and open source, with widgets.',
      features: [
        'A clear compass, true or magnetic north, with the declination and accuracy',
        'The town you’re in, the date and time, on a bar the colour of the sky',
        'Elevation in feet and metres at once',
        'Six coordinate formats, from decimal degrees to MGRS and Plus Codes',
        'Lock a bearing or mark a spot, and see how far you’ve turned or walked',
        'Night mode, all in red, to keep your night vision',
      ],
      platforms: {
        ios: { req: 'iOS 17 or later', get: [
          { kind: 'appstore', url: 'https://apps.apple.com/app/id6831731564' },
          { kind: 'testflight', url: 'https://testflight.apple.com/join/b2g6WgZb' } ] },
        android: { req: 'Android 8.0 or later', get: [
          { kind: 'apk', url: 'https://github.com/bradleycowdrey/bearings/releases/latest/download/Bearings.apk' } ] },
        mac: { req: 'macOS 14 or later', get: [
          { kind: 'dmg', url: 'https://github.com/bradleycowdrey/bearings/releases/latest/download/Bearings.dmg' } ] },
        web: { req: 'Any modern browser', get: [ { kind: 'web', url: 'https://bradcowdrey.com/bearings/app.html' } ] },
      },
    },
    {
      id: 'golden-hour',
      name: 'Golden Hour',
      subtitle: 'Sunset forecast and evening planner',
      headline: 'Which evenings are worth it.',
      category: 'Weather',
      status: 'Preview',
      version: '0.8.0',
      repo: 'bradleycowdrey/golden-hour',
      page: 'https://bradleycowdrey.github.io/golden-hour/',
      changelog: 'https://github.com/bradleycowdrey/golden-hour#readme',
      sky: ['#2B2552', '#C2705A'],
      foot: '#2B2552',
      shots: 6,
      about: 'Rates every coming sunset from 0.0 to 5.0 stars for the places you care about, says which evenings to go and which to skip, and plans the good ones: where to watch from, when to leave and what to bring.',
      features: [
        'A star rating for each evening, led by the colour in the clouds',
        'Go, Maybe or Skip, with one plain sentence of why',
        'Where to watch from: landmarks, adventures and dining with a view',
        'The moon this evening, and golden hour, sunset and last light',
        'Add it to your Home Screen; it works like an app',
      ],
      platforms: {
        web: { req: 'Any modern browser · add it to your Home Screen', get: [
          { kind: 'web', url: 'https://bradleycowdrey.github.io/golden-hour/' } ] },
      },
    },
  ],
};
