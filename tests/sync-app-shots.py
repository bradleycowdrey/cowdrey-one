#!/usr/bin/env python3
"""Refreshes Cowdrey One's copies of each app's App Store pictures (web/apps/shots/<id>-N.webp).

Cowdrey One shows every app's iPhone App Store screenshots: the first on its Discover card, all of them on its page.
They are copies, 600 px wide, of the pictures each app's own repository makes on the family standard
(design/app-store/README.md). When an app remakes its pictures, run this again so Cowdrey One shows the same ones:

    npm run shots            # every app
    npm run shots -- meridian bearings

Then `npm run screens` (Cowdrey One's own App Store pictures show these), `npm test`, and commit.
Needs git and Pillow (pip install pillow). It only reads the other repositories.
"""
import glob
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHOTS = os.path.join(ROOT, 'web', 'apps', 'shots')
SIZE = (1320, 2868)      # the App Store's iPhone 6.9" picture, as every app makes it
WIDTH = 600              # what Cowdrey One keeps

# Where each app's current iPhone App Store pictures are: repository, branch, and the files in App Store order.
SOURCES = {
    'cowdrey-pdf': ('bradleycowdrey/cowdrey-pdf', 'main', 'docs/app-store/iphone-*.png'),
    'cowdrey-md': ('bradleycowdrey/cowdrey-md', 'main', 'docs/app-store/iphone-*.png'),
    # Meridian's and Bearings' App Store workflows write each run's pictures to their ci-appstore branch, and Two
    # Above's to its appstore-screenshots branch (its repository keeps the app's first name, two-degrees).
    'meridian': ('bradleycowdrey/meridian', 'ci-appstore', 'screenshots/[0-9]*.png'),
    'two-degrees': ('bradleycowdrey/two-degrees', 'appstore-screenshots', 'framed/iphone-*.png'),
    'bearings': ('bradleycowdrey/bearings', 'ci-appstore', 'iphone-[0-9]-*.png'),
    'golden-hour': ('bradleycowdrey/golden-hour', 'main', 'docs/app-store/iphone-*.png'),
}


def catalog_count(app):
    """How many pictures web/catalog.js says the app has (its `shots`), or 0."""
    text = open(os.path.join(ROOT, 'web', 'catalog.js'), encoding='utf-8').read()
    block = re.search(r"id: '%s',(.*?)(?=\n\s+id: '|\Z)" % re.escape(app), text, re.S)
    if not block:
        sys.exit(f'{app}: not in web/catalog.js')
    count = re.search(r'\bshots: (\d+)', block.group(1))
    return int(count.group(1)) if count else 0


def sync(app):
    repo, ref, pattern = SOURCES[app]
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(['git', 'clone', '-q', '--depth', '1', '-b', ref, f'https://github.com/{repo}', tmp], check=True)
        commit = subprocess.run(['git', '-C', tmp, 'log', '-1', '--format=%h %ad', '--date=short'], check=True,
                                capture_output=True, text=True).stdout.strip()
        files = sorted(glob.glob(os.path.join(tmp, pattern)))
        if not files:
            sys.exit(f'{app}: no pictures match {pattern} on {repo} {ref}')
        for n, f in enumerate(files, 1):
            im = Image.open(f).convert('RGB')
            if im.size != SIZE:
                sys.exit(f'{app}: {os.path.basename(f)} is {im.size[0]} x {im.size[1]}, not {SIZE[0]} x {SIZE[1]}')
            im = im.resize((WIDTH, round(SIZE[1] * WIDTH / SIZE[0])), Image.LANCZOS)
            im.save(os.path.join(SHOTS, f'{app}-{n}.webp'), 'WEBP', quality=82, method=6)
        # Pictures the app no longer has.
        for old in glob.glob(os.path.join(SHOTS, f'{app}-*.webp')):
            if int(re.search(r'-(\d+)\.webp$', old).group(1)) > len(files):
                os.remove(old)
    print(f'{app}: {len(files)} pictures from {repo} {ref} ({commit})')
    if catalog_count(app) != len(files):
        print(f'  -> set `shots: {len(files)}` for {app} in web/catalog.js (it says {catalog_count(app)})')
        return False
    return True


if __name__ == '__main__':
    apps = sys.argv[1:] or list(SOURCES)
    unknown = [a for a in apps if a not in SOURCES]
    if unknown:
        sys.exit(f'unknown app: {", ".join(unknown)} (known: {", ".join(SOURCES)})')
    os.makedirs(SHOTS, exist_ok=True)
    ok = all([sync(a) for a in apps])
    sys.exit(0 if ok else 1)
