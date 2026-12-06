"""Publish the verified D2 patch assets, never game images, to the existing repo.

Run only for an explicitly authorized release. Uses the workspace's existing
GITHUB_TOKEN without printing or storing it. An uploaded draft is published
only after both assets match the local sizes and server-side digests.
"""
import hashlib
import json
from pathlib import Path
import subprocess
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
REPO = 'kimjh-eclipse/disgaea2-psp-korean'
TAG = 'v20261206'
PACKAGE = ROOT / f'release_{TAG}' / f'D2_Korean_{TAG}'
ASSETS = (PACKAGE.parent / f'D2_Korean_{TAG}.zip', PACKAGE / f'D2_JP_KR_{TAG}.xdelta')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def main():
    credential = next((line.split('=', 1)[1].strip().strip('\"').strip("'")
                       for line in (ROOT.parent / '.env').read_text(encoding='utf-8-sig').splitlines()
                       if line.startswith('GITHUB_TOKEN=')), None)
    assert credential, 'GitHub release credential missing'
    headers = {'Authorization': 'Bearer ' + credential, 'User-Agent': 'D2-Korean-release',
               'Accept': 'application/vnd.github+json', 'Content-Type': 'application/json',
               'X-GitHub-Api-Version': '2022-11-28'}

    def api(route, payload=None, method=None):
        data = None if payload is None else json.dumps(payload).encode('utf-8')
        request = urllib.request.Request('https://api.github.com/repos/' + REPO + route,
                                         data=data, headers=headers, method=method)
        with urllib.request.urlopen(request, timeout=60) as response:
            return json.load(response)

    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    assert api('/git/ref/heads/main')['object']['sha'] == commit, 'Push the matching source commit first'
    body = (PACKAGE.parent / 'RELEASE_NOTES.md').read_text(encoding='utf-8')
    for path in ASSETS:
        assert path.is_file() and path.suffix in ('.zip', '.xdelta'), path
    try:
        release = api('/releases/tags/' + TAG)
        assert release['draft'], 'Release is already public; refusing to overwrite it'
        assert release['target_commitish'] == commit, 'Existing draft targets another source commit'
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        release = api('/releases', {'tag_name': TAG, 'target_commitish': commit,
                                   'name': '마계전기 디스가이아 2 PORTABLE 한국어 패치 ' + TAG,
                                   'body': body, 'draft': True, 'prerelease': False})
    upload = release['upload_url'].split('{', 1)[0]
    assert upload.startswith('https://uploads.github.com/repos/' + REPO + '/releases/')
    for path in ASSETS:
        expected = sha(path)
        existing = next((a for a in release['assets'] if a['name'] == path.name), None)
        if existing is None:
            request = urllib.request.Request(upload + '?' + urllib.parse.urlencode({'name': path.name}),
                                             data=path.read_bytes(), method='POST',
                                             headers={**headers, 'Content-Type': 'application/octet-stream'})
            with urllib.request.urlopen(request, timeout=180) as response:
                existing = json.load(response)
        assert existing['size'] == path.stat().st_size, 'Uploaded asset size mismatch'
        assert existing.get('digest') == 'sha256:' + expected, 'Uploaded asset digest mismatch'
        print('Uploaded and verified:', path.name, expected, flush=True)
    release = api('/releases/' + str(release['id']), {'draft': False, 'make_latest': 'true'}, 'PATCH')
    assert not release['draft']
    for path in ASSETS:
        asset = next(a for a in release['assets'] if a['name'] == path.name)
        request = urllib.request.Request(asset['browser_download_url'], headers={'User-Agent': 'D2-Korean-check'})
        with urllib.request.urlopen(request, timeout=90) as response:
            actual = hashlib.file_digest(response, 'sha256').hexdigest()
        assert actual == sha(path), 'Public download differs from verified package'
        print('Public download verified:', asset['browser_download_url'], flush=True)
    assert api('/releases/latest')['tag_name'] == TAG, 'Latest release did not update'
    print('Published:', release['html_url'], flush=True)


if __name__ == '__main__':
    main()
