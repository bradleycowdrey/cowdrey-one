"""Fill in the Cowdrey One App Store listing through the App Store Connect API.
(Adapted from the same script in the Cowdrey.MD repository.)

Reads docs/app-store/listing.json and the screenshots beside it. Sets the category, content rights, age rating,
price (free), availability, each version's text and screenshots and the App Review details, and attaches the newest
processed build of the version in tauri.conf.json. iPhone, iPad and Mac share one app record (universal purchase);
listing.json's "mac" section gives the Mac text and screenshots.

With --build-only ios|mac (after a build uploads) it only attaches that build, so text edited by hand in App Store
Connect is kept. A version that is with Apple or released is never touched.

With --submit ios|mac it changes nothing in the listing: it checks that the version is complete and submits it to App
Review. Only a run started by hand with that choice does this; no push or build ever submits.

Each step runs on its own and reports what happened, so one refusal doesn't stop the rest.
Environment: APPLE_API_ISSUER, APPLE_API_KEY (key ID), P8 (private key text).
"""
import hashlib, json, os, sys, time, urllib.error, urllib.request

import jwt

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHOTS = os.path.join(ROOT, 'docs', 'app-store')
L = json.load(open(os.path.join(SHOTS, 'listing.json')))
VERSION = json.load(open(os.path.join(ROOT, 'desktop', 'src-tauri', 'tauri.conf.json')))['version']
API = 'https://api.appstoreconnect.apple.com'
results = []


def token():
    now = int(time.time())
    return jwt.encode({'iss': os.environ['APPLE_API_ISSUER'].strip(), 'iat': now, 'exp': now + 900, 'aud': 'appstoreconnect-v1'},
                      os.environ['P8'].replace('\r', '').strip(), algorithm='ES256',
                      headers={'kid': os.environ['APPLE_API_KEY'].strip(), 'typ': 'JWT'})


class ApiError(Exception):
    pass


def call(method, path, body=None):
    url = path if path.startswith('http') else API + path
    req = urllib.request.Request(url, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as r:
            raw = r.read()
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        text = e.read().decode(errors='replace')
        try:
            errs = json.loads(text)['errors']
            parts = []
            for x in errs:
                parts.append(f"{x.get('title')}: {x.get('detail')}")
                # Apple puts the real reasons a resource can't be submitted under meta.associatedErrors.
                for path, subs in ((x.get('meta') or {}).get('associatedErrors') or {}).items():
                    for y in subs:
                        parts.append(f"  · {y.get('code')}: {y.get('detail') or y.get('title')}")
            text = '\n'.join(parts)
        except Exception:
            pass
        raise ApiError(f'{method} {path.split("?")[0]} → HTTP {e.code}: {text}')


def step(name):
    def wrap(fn):
        def run(*a):
            try:
                out = fn(*a)
                results.append(('OK', name, out or ''))
                return out
            except Exception as e:
                results.append(('NEEDS YOU', name, str(e)))
        run.raw = fn
        return run
    return wrap


def rel(type_, id_):
    return {'data': {'type': type_, 'id': id_}}


app = call('GET', f"/v1/apps?filter[bundleId]={L['bundleId']}")['data'][0]
APP = app['id']
print(f"App: {app['attributes']['name']} ({APP}), version {VERSION}")


@step('Content rights: no third-party content')
def content_rights():
    call('PATCH', f'/v1/apps/{APP}', {'data': {'type': 'apps', 'id': APP, 'attributes': {'contentRightsDeclaration': 'DOES_NOT_USE_THIRD_PARTY_CONTENT'}}})


def editable_app_info():
    infos = call('GET', f'/v1/apps/{APP}/appInfos')['data']
    live = ('READY_FOR_DISTRIBUTION', 'READY_FOR_SALE', 'REPLACED_WITH_NEW_INFO')
    for i in infos:
        if i['attributes'].get('state') not in live and i['attributes'].get('appStoreState') not in live:
            return i
    return infos[0]


@step('Category')
def category(info):
    call('PATCH', f"/v1/appInfos/{info['id']}", {'data': {'type': 'appInfos', 'id': info['id'], 'relationships': {
        'primaryCategory': rel('appCategories', L['primaryCategory'])}}})


@step('Subtitle and privacy policy URL')
def info_text(info):
    locs = call('GET', f"/v1/appInfos/{info['id']}/appInfoLocalizations")['data']
    loc = next((x for x in locs if x['attributes']['locale'] == L['locale']), locs[0])
    call('PATCH', f"/v1/appInfoLocalizations/{loc['id']}", {'data': {'type': 'appInfoLocalizations', 'id': loc['id'], 'attributes': {
        'subtitle': L['subtitle'], 'privacyPolicyUrl': L['privacyPolicyUrl']}}})


@step('Age rating: 4+ (none of the listed content)')
def age_rating(info):
    decl = call('GET', f"/v1/appInfos/{info['id']}/ageRatingDeclaration")['data']
    want = {}
    for k, v in decl['attributes'].items():
        if isinstance(v, bool) or k in ('gambling', 'unrestrictedWebAccess', 'lootBox', 'messagingAndChat', 'parentalControls',
                                        'ageAssurance', 'userGeneratedContent', 'advertising', 'healthOrWellnessTopics', 'seventeenPlus'):
            want[k] = False
        elif k in ('kidsAgeBand', 'ageRatingOverride', 'ageRatingOverrideV2', 'koreaAgeRatingOverride', 'developerAgeRatingInfoUrl'):
            continue
        else:
            want[k] = 'NONE'
    skipped = []
    for _ in range(12):  # drop any field Apple refuses and try again
        try:
            call('PATCH', f"/v1/ageRatingDeclarations/{decl['id']}", {'data': {'type': 'ageRatingDeclarations', 'id': decl['id'], 'attributes': want}})
            return f"set {len(want)} answers" + (f"; set these by hand: {', '.join(skipped)}" if skipped else '')
        except ApiError as e:
            bad = next((k for k in want if k in str(e)), None)
            if not bad:
                raise
            skipped.append(bad); want.pop(bad)
    raise ApiError('too many refused answers: ' + ', '.join(skipped))


@step('Price: free')
def price():
    points = call('GET', f'/v1/apps/{APP}/appPricePoints?filter[territory]=USA&limit=200')['data']
    free = next(p for p in points if float(p['attributes']['customerPrice']) == 0)
    call('POST', '/v1/appPriceSchedules', {
        'data': {'type': 'appPriceSchedules', 'relationships': {
            'app': rel('apps', APP), 'baseTerritory': rel('territories', 'USA'),
            'manualPrices': {'data': [{'type': 'appPrices', 'id': '${free}'}]}}},
        'included': [{'type': 'appPrices', 'id': '${free}', 'attributes': {'startDate': None},
                      'relationships': {'appPricePoint': rel('appPricePoints', free['id'])}}]})


@step('Availability: every country and region')
def availability():
    terr, url = [], '/v1/territories?limit=200'
    while url:
        page = call('GET', url)
        terr += [t['id'] for t in page['data']]
        url = page.get('links', {}).get('next')
    try:
        call('POST', '/v2/appAvailabilities', {
            'data': {'type': 'appAvailabilities', 'attributes': {'availableInNewTerritories': True}, 'relationships': {
                'app': rel('apps', APP),
                'territoryAvailabilities': {'data': [{'type': 'territoryAvailabilities', 'id': f'${{{t}}}'} for t in terr]}}},
            'included': [{'type': 'territoryAvailabilities', 'id': f'${{{t}}}', 'attributes': {'available': True},
                          'relationships': {'territory': rel('territories', t)}} for t in terr]})
    except ApiError as e:
        if '409' in str(e) and 'already' in str(e).lower():
            return 'already set'
        raise
    return f'{len(terr)} territories'


# States in which a version is with Apple or released: the script never edits or resubmits it then.
LOCKED = ('READY_FOR_REVIEW', 'WAITING_FOR_REVIEW', 'IN_REVIEW', 'PENDING_DEVELOPER_RELEASE', 'PENDING_APPLE_RELEASE',
          'PROCESSING_FOR_APP_STORE', 'PROCESSING_FOR_DISTRIBUTION', 'ACCEPTED', 'READY_FOR_SALE', 'READY_FOR_DISTRIBUTION',
          'PREORDER_READY_FOR_SALE')
PLATFORM_NAME = {'IOS': 'iOS', 'MAC_OS': 'macOS'}


def version_state(platform='IOS'):
    """The App Store version of this exact version number on one platform: (version, state), or (None, None)."""
    vs = call('GET', f'/v1/apps/{APP}/appStoreVersions?filter[platform]={platform}&filter[versionString]={VERSION}&limit=5')['data']
    v = next((x for x in vs if x['attributes']['versionString'] == VERSION), None)
    if not v:
        return None, None
    a = v['attributes']
    return v, a.get('appStoreState') or a.get('appVersionState')


def report_state(platform='IOS'):
    """Print the version's state, as App Store Connect shows it. Returns the state."""
    v, st = version_state(platform)
    a = (v or {}).get('attributes', {})
    detail = f" (appVersionState {a.get('appVersionState')})" if a.get('appVersionState') and a.get('appVersionState') != st else ''
    print(f"{PLATFORM_NAME[platform]} App Store version {VERSION}: {st or 'not created'}{detail}", flush=True)
    return st


def editable_version(platform='IOS'):
    vs = call('GET', f'/v1/apps/{APP}/appStoreVersions?filter[platform]={platform}&limit=20')['data']
    open_states = ('PREPARE_FOR_SUBMISSION', 'DEVELOPER_REJECTED', 'REJECTED', 'METADATA_REJECTED', 'INVALID_BINARY')
    v = next((x for x in vs if x['attributes'].get('appStoreState') in open_states or x['attributes'].get('appVersionState') in open_states), None)
    if v:
        return v
    return call('POST', '/v1/appStoreVersions', {'data': {'type': 'appStoreVersions', 'attributes': {'platform': platform, 'versionString': VERSION},
                                                         'relationships': {'app': rel('apps', APP)}}})['data']


@step(f'Version number and copyright')
def version_fields(v):
    call('PATCH', f"/v1/appStoreVersions/{v['id']}", {'data': {'type': 'appStoreVersions', 'id': v['id'], 'attributes': {
        'versionString': VERSION, 'copyright': L['copyright']}}})
    return VERSION


@step('Build: newest processed upload of this version')
def attach_build(v, platform='IOS', tries=45):
    # Right after an upload, Apple takes 5–30 minutes to process the build: wait for it.
    # Only builds of this platform: the Mac App Store builds share the app record and version numbers.
    for _ in range(tries):
        builds = call('GET', f'/v1/builds?filter[app]={APP}&filter[preReleaseVersion.version]={VERSION}'
                             f'&filter[preReleaseVersion.platform]={platform}&sort=-uploadedDate&limit=10')['data']
        ok = [b for b in builds if b['attributes'].get('processingState') == 'VALID' and not b['attributes'].get('expired')]
        if ok or not any(b['attributes'].get('processingState') == 'PROCESSING' for b in builds) and builds:
            break
        if not builds and platform == 'MAC_OS':  # nothing uploaded (the Mac workflow waits until its upload is listed)
            break
        print('Waiting for Apple to process the build…', flush=True); time.sleep(60)
    if not ok:
        states = ', '.join(b['attributes'].get('processingState', '?') for b in builds) or 'none uploaded'
        raise ApiError(f'no processed build of {VERSION} yet ({states}). Run this again once Apple has processed it.')
    b = ok[0]
    call('PATCH', f"/v1/appStoreVersions/{v['id']}/relationships/build", rel('builds', b['id']))
    return f"build {b['attributes']['version']}"


def version_localization(v):
    locs = call('GET', f"/v1/appStoreVersions/{v['id']}/appStoreVersionLocalizations")['data']
    return next((x for x in locs if x['attributes']['locale'] == L['locale']), locs[0])


@step('Description, keywords, promotional text, support and marketing URLs')
def version_text(loc, T=None):
    T = T or L  # the Mac section overrides some fields; the rest come from the iPhone listing
    call('PATCH', f"/v1/appStoreVersionLocalizations/{loc['id']}", {'data': {'type': 'appStoreVersionLocalizations', 'id': loc['id'], 'attributes': {
        'description': T.get('description', L['description']), 'keywords': T.get('keywords', L['keywords']),
        'promotionalText': T.get('promotionalText', L['promotionalText']),
        'supportUrl': T.get('supportUrl', L['supportUrl']), 'marketingUrl': T.get('marketingUrl', L['marketingUrl'])}}})


def review_phone():
    """The App Review phone number entered by hand in App Store Connect for the iOS version (never stored in the
    repository and never printed): this version's iOS review details first, else the newest iOS version's."""
    vs = call('GET', f'/v1/apps/{APP}/appStoreVersions?filter[platform]=IOS&limit=20')['data']
    vs.sort(key=lambda x: x['attributes']['versionString'] != VERSION)
    for x in vs:
        try:
            d = call('GET', f"/v1/appStoreVersions/{x['id']}/appStoreReviewDetail")['data']
        except ApiError:
            continue
        phone = ((d or {}).get('attributes') or {}).get('contactPhone')
        if phone:
            return phone
    d = call('GET', f'/v1/apps/{APP}/betaAppReviewDetail')['data']  # the one entered for TestFlight
    return ((d or {}).get('attributes') or {}).get('contactPhone')


@step('App Review contact and notes (add a phone number by hand)')
def review(v, extra=None, copy_phone=False):
    attrs = dict(L['review'])
    attrs.update(extra or {})
    try:
        d = call('GET', f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail")['data']
    except ApiError:
        d = None
    note = ''
    if copy_phone:
        # The contact phone already in App Store Connect (another version's, or TestFlight's).
        if d and (d.get('attributes') or {}).get('contactPhone'):
            note = 'contact phone already set'
        else:
            phone = review_phone()
            if not phone:
                raise ApiError('no App Review phone number to copy. Add one in App Store Connect > '
                               f'Cowdrey One > {VERSION} > App Review Information > Contact Information > Phone number.')
            attrs['contactPhone'] = phone
            note = 'contact phone copied from App Store Connect'
    try:
        if d:
            call('PATCH', f"/v1/appStoreReviewDetails/{d['id']}", {'data': {'type': 'appStoreReviewDetails', 'id': d['id'], 'attributes': attrs}})
        else:
            call('POST', '/v1/appStoreReviewDetails', {'data': {'type': 'appStoreReviewDetails', 'attributes': attrs,
                                                                'relationships': {'appStoreVersion': rel('appStoreVersions', v['id'])}}})
    except ApiError as e:
        # The log is public: never let the phone number through in an error message.
        raise ApiError(str(e).replace(attrs['contactPhone'], '***') if attrs.get('contactPhone') else str(e)) from None
    return f"{attrs.get('contactFirstName')} {attrs.get('contactLastName')}, {attrs.get('contactEmail')}, notes" + (f'; {note}' if note else '')


def upload_set(loc, display, files):
    sets = call('GET', f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")['data']
    s = next((x for x in sets if x['attributes']['screenshotDisplayType'] == display), None)
    if not s:
        s = call('POST', '/v1/appScreenshotSets', {'data': {'type': 'appScreenshotSets', 'attributes': {'screenshotDisplayType': display},
                                                          'relationships': {'appStoreVersionLocalization': rel('appStoreVersionLocalizations', loc['id'])}}})['data']
    existing = call('GET', f"/v1/appScreenshotSets/{s['id']}/appScreenshots")['data']
    want = [(n, hashlib.md5(open(os.path.join(SHOTS, n), 'rb').read()).hexdigest()) for n in files]
    have = [(x['attributes'].get('fileName'), x['attributes'].get('sourceFileChecksum')) for x in existing]
    # Keep an identical set unless Apple failed to process one; one still processing just needs time.
    if have == want and not any((x['attributes'].get('assetDeliveryState') or {}).get('state') == 'FAILED' for x in existing):
        return f'{len(files)} already uploaded'
    for old in existing:  # replace, don't pile up
        call('DELETE', f"/v1/appScreenshots/{old['id']}")
    for name in files:
        data = open(os.path.join(SHOTS, name), 'rb').read()
        shot = call('POST', '/v1/appScreenshots', {'data': {'type': 'appScreenshots', 'attributes': {'fileName': name, 'fileSize': len(data)},
                                                          'relationships': {'appScreenshotSet': rel('appScreenshotSets', s['id'])}}})['data']
        for op in shot['attributes']['uploadOperations']:
            part = data[op['offset']:op['offset'] + op['length']]
            req = urllib.request.Request(op['url'], data=part, method=op['method'],
                                         headers={h['name']: h['value'] for h in op.get('requestHeaders', [])})
            urllib.request.urlopen(req).read()
        call('PATCH', f"/v1/appScreenshots/{shot['id']}", {'data': {'type': 'appScreenshots', 'id': shot['id'], 'attributes': {
            'uploaded': True, 'sourceFileChecksum': hashlib.md5(data).hexdigest()}}})
    return f'{len(files)} uploaded'


def fill_in(platform, T, build_only):
    """One platform's App Store version: its number, build, text, App Review details and screenshots."""
    name = PLATFORM_NAME[platform]
    if report_state(platform) in LOCKED:
        print(f'{name}: version {VERSION} is with Apple or released, so it is left as it is.')
        return
    try:
        v = editable_version(platform)
    except ApiError as e:
        results.append(('NEEDS YOU', f'{name}: version', str(e)))
        return
    if platform == 'IOS' and not build_only:
        info = editable_app_info()
        for fn in (category, info_text, age_rating):
            fn(info)
        for fn in (content_rights, price, availability):
            fn()
    step(f'{name}: version number and copyright')(version_fields.raw)(v)
    step(f'{name}: newest processed build')(attach_build.raw)(v, platform, 45 if build_only else 2)
    if build_only:
        return
    loc = version_localization(v)
    step(f'{name}: description, keywords, promotional text, URLs')(version_text.raw)(loc, T)
    step(f'{name}: App Review contact and notes')(review.raw)(v, None, True)
    for display, files in T['screenshots'].items():
        step(f'{name}: screenshots, {display}')(upload_set)(loc, display, files)


def not_ready(v, T):
    """What the version still lacks, in words; empty when it can be submitted."""
    lacks = []
    b = call('GET', f"/v1/appStoreVersions/{v['id']}/build")['data']
    if not b or b['attributes'].get('processingState') != 'VALID':
        lacks.append('a processed build')
    else:
        print(f"Build {b['attributes']['version']}, uploaded {b['attributes']['uploadedDate']}")
    d = call('GET', f"/v1/appStoreVersions/{v['id']}/appStoreReviewDetail")['data']
    if not ((d or {}).get('attributes') or {}).get('contactPhone'):
        lacks.append('the App Review phone number')
    loc = version_localization(v)
    if loc['attributes'].get('description') != T['description']:
        lacks.append('the description in listing.json')
    sets = {x['attributes']['screenshotDisplayType']: x['id']
            for x in call('GET', f"/v1/appStoreVersionLocalizations/{loc['id']}/appScreenshotSets")['data']}
    for display, files in T['screenshots'].items():
        shots = call('GET', f'/v1/appScreenshotSets/{sets[display]}/appScreenshots')['data'] if display in sets else []
        done = sum((x['attributes'].get('assetDeliveryState') or {}).get('state') == 'COMPLETE' for x in shots)
        if done != len(files):
            lacks.append(f'{len(files)} processed {display} screenshots (it has {done})')
    print(f"Release after approval: {v['attributes'].get('releaseType')}")
    return lacks


def submit(platform, T):
    """Submits this exact version to App Review, once it is complete."""
    name = PLATFORM_NAME[platform]
    v, state = version_state(platform)
    if state in LOCKED:
        print(f'{name} {VERSION} is already {state}.')
        return
    if not v:
        sys.exit(f'{name} has no version {VERSION} to submit.')
    lacks = not_ready(v, T)
    if lacks:
        sys.exit(f'{name} {VERSION} was not submitted. It still needs: ' + '; '.join(lacks) + '.')
    subs = call('GET', f'/v1/reviewSubmissions?filter[app]={APP}&filter[platform]={platform}&limit=20')['data']
    # An earlier try that stopped half way leaves a draft: use it, rather than open a second one.
    draft = next((x for x in subs if x['attributes'].get('state') == 'READY_FOR_REVIEW'), None)
    if not draft:
        draft = call('POST', '/v1/reviewSubmissions', {'data': {'type': 'reviewSubmissions', 'attributes': {'platform': platform},
                                                               'relationships': {'app': rel('apps', APP)}}})['data']
    items = call('GET', f"/v1/reviewSubmissions/{draft['id']}/items?include=appStoreVersion&limit=50")['data']
    if not any((i['relationships'].get('appStoreVersion', {}).get('data') or {}).get('id') == v['id'] for i in items):
        call('POST', '/v1/reviewSubmissionItems', {'data': {'type': 'reviewSubmissionItems', 'relationships': {
            'reviewSubmission': rel('reviewSubmissions', draft['id']), 'appStoreVersion': rel('appStoreVersions', v['id'])}}})
    call('PATCH', f"/v1/reviewSubmissions/{draft['id']}", {'data': {'type': 'reviewSubmissions', 'id': draft['id'], 'attributes': {'submitted': True}}})
    for _ in range(15):
        state = version_state(platform)[1]
        if state in ('WAITING_FOR_REVIEW', 'IN_REVIEW'):
            print(f'CONFIRMED: {name} {VERSION} is {state}.')
            return
        time.sleep(20)
    sys.exit(f'{name} {VERSION} was sent, but App Store Connect shows {state}. Check it there.')


if '--submit' in sys.argv:
    try:
        submit(*{'ios': ('IOS', L), 'mac': ('MAC_OS', L['mac'])}[sys.argv[sys.argv.index('--submit') + 1]])
    except ApiError as e:
        sys.exit(f'Apple refused the submission:\n{e}')
    sys.exit(0)

only = sys.argv[sys.argv.index('--build-only') + 1] if '--build-only' in sys.argv else None
if only != 'mac':
    fill_in('IOS', L, bool(only))
if only != 'ios':
    fill_in('MAC_OS', L['mac'], bool(only))

print('\nApp Store listing for Cowdrey One', VERSION, '(nothing is submitted for review)')
for status, name, detail in results:
    print(f"[{status}] {name}" + (f" — {detail}" if detail else ''))
    if status != 'OK':
        print(f"::warning::{name}: " + detail.replace('\n', ' '))
print('App Privacy ("Data Not Collected") is answered by hand in App Store Connect, once per app.')
