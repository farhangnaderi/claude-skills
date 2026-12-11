"""Render an HTML page (or a page fragment without <html>/<head>) to PDF with headless Firefox via geckodriver's
WebDriver print endpoint. Reuses a geckodriver already listening on --port (snap-confined geckodriver may not be
killable), otherwise starts one.

    python3 html_to_pdf.py paper.html paper.pdf [--page letter|a4] [--port 4446]
"""
import argparse, base64, json, os, shutil, subprocess, tempfile, time, urllib.request

PAGES = {'letter': (21.59, 27.94), 'a4': (21.0, 29.7)}


def call(port, method, path, body=None):
    req = urllib.request.Request(f'http://127.0.0.1:{port}{path}', method=method,
                                 data=None if body is None else json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read() or b'{}')


def alive(port):
    try:
        return call(port, 'GET', '/status')['value']['ready']
    except Exception:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('html'); ap.add_argument('pdf')
    ap.add_argument('--page', default='letter', choices=PAGES)
    ap.add_argument('--port', type=int, default=4446)
    ap.add_argument('--margin-cm', type=float, default=1.9)
    ap.add_argument('--wait', type=float, default=4.0, help='seconds for fonts/SVG to load')
    a = ap.parse_args()
    if not alive(a.port):
        gd = shutil.which('geckodriver') or '/snap/bin/geckodriver'
        subprocess.Popen([gd, '--port', str(a.port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        for _ in range(50):
            if alive(a.port):
                break
            time.sleep(0.2)
        else:
            raise SystemExit('geckodriver did not start (is Firefox installed?)')
    src = open(a.html, encoding='utf-8').read()
    if '<html' not in src[:2000].lower():      # artifact pages are fragments: wrap them
        src = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
               'content="width=device-width,initial-scale=1"><style>body{margin:0}</style></head><body>' + src + '</body></html>')
    # Firefox under snap can only read files in the home directory
    tmp = tempfile.NamedTemporaryFile('w', suffix='.html', dir=os.path.expanduser('~'), delete=False, encoding='utf-8')
    tmp.write(src); tmp.close()
    sid = call(a.port, 'POST', '/session', {'capabilities': {'alwaysMatch': {'moz:firefoxOptions': {'args': ['-headless']}}}})['value']['sessionId']
    try:
        call(a.port, 'POST', f'/session/{sid}/url', {'url': 'file://' + tmp.name})
        time.sleep(a.wait)
        w, h = PAGES[a.page]; m = a.margin_cm
        pdf = call(a.port, 'POST', f'/session/{sid}/print', {'background': True, 'page': {'width': w, 'height': h},
                   'margin': {'top': m, 'bottom': m, 'left': m + 0.1, 'right': m + 0.1}, 'shrinkToFit': True})['value']
        open(a.pdf, 'wb').write(base64.b64decode(pdf))
    finally:
        call(a.port, 'DELETE', f'/session/{sid}')
        os.unlink(tmp.name)
    print('wrote', a.pdf, os.path.getsize(a.pdf), 'bytes')


if __name__ == '__main__':
    main()
