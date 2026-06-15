#!/usr/bin/env python3
"""
Pull the original DICOM for your AdventHealth MR study out of the XERO viewer.

Mechanism (reverse-engineered from the HAR):
  GET /wado/?requestType=WADO
        &studyUID=<study>&seriesUID=<series>&objectUID=<instance>
        &contentType=application/dicom&ae=local
  -> returns the original DICOM Part-10 object for that instance.

Auth is a browser session cookie. The session expires fast, so you MUST paste a
FRESH cookie each run (see cookie.txt instructions below). If the cookie is
stale the server answers 302 -> /?returnTo=... (the login page) and this script
aborts immediately telling you to refresh it.

Usage:
  1. Log in to https://myimaging.adventhealth.com and open your study.
  2. DevTools (F12) -> Network -> click any ".../wado/?..." request ->
     Headers -> Request Headers -> copy the entire 'Cookie:' value.
  3. Paste it into a file next to this script called  cookie.txt
  4. python3 fetch_dicom.py
  Resumable: re-run any time; already-downloaded valid files are skipped.
"""
import os, sys, time, urllib.parse, urllib.request, urllib.error, gzip, io

STUDY_UID = "1.2.124.113532.62467.17214.15664.20190712.174145.141660657"
HOST      = "https://myimaging.adventhealth.com"
MANIFEST  = "manifest.tsv"          # series_uid <TAB> object_uid  (981 rows)
OUTDIR    = "dicom"
COOKIEF   = "cookie.txt"
UA        = ("Mozilla/5.0 (X11; Linux x86_64; rv:128.0) "
            "Gecko/20100101 Firefox/128.0")
SLEEP     = 0.15                     # be polite to the server
RETRIES   = 3

def load_cookie():
    if not os.path.exists(COOKIEF):
        sys.exit(f"ERROR: {COOKIEF} not found. See the header of this script for "
                 f"how to copy a fresh Cookie value from your logged-in browser.")
    c = open(COOKIEF).read().strip()
    if c.lower().startswith("cookie:"):
        c = c.split(":", 1)[1].strip()
    if not c:
        sys.exit(f"ERROR: {COOKIEF} is empty.")
    # HTTP header values must be latin-1 encodable. A stray non-latin-1 char
    # (classically U+2026 '…') means the cookie was copied from DevTools while
    # visually truncated — real bytes are missing, so the cookie is unusable.
    bad = next(((i, ch) for i, ch in enumerate(c) if ord(ch) > 255), None)
    if bad:
        i, ch = bad
        sys.exit(
            f"ERROR: {COOKIEF} contains a non-ASCII char U+{ord(ch):04X} {ch!r} "
            f"at position {i}. This means you copied a TRUNCATED cookie (DevTools "
            f"shows long values with a '…' in the middle). Re-copy the full value: "
            f"in DevTools Network, right-click the wado request -> Copy -> "
            f"'Copy as cURL', and paste the full -H 'Cookie: ...' value, OR "
            f"right-click the Cookie header -> 'Copy value'.")
    return c

def fetch(cookie, series, obj):
    q = urllib.parse.urlencode({
        "requestType": "WADO", "studyUID": STUDY_UID,
        "seriesUID": series, "objectUID": obj,
        "contentType": "application/dicom", "ae": "local",
    })
    req = urllib.request.Request(
        f"{HOST}/wado/?{q}",
        headers={"Cookie": cookie, "User-Agent": UA,
                 "Accept": "application/dicom", "Accept-Encoding": "gzip"})
    # do NOT follow redirects — a 302 means the session died.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k): return None
    opener = urllib.request.build_opener(NoRedirect)
    try:
        r = opener.open(req, timeout=120)
    except urllib.error.HTTPError as e:
        if e.code in (301, 302, 303, 307, 401, 403):
            sys.exit("\nSESSION EXPIRED (server redirected to login). "
                     "Grab a fresh Cookie into cookie.txt and re-run — "
                     "already-downloaded files will be skipped.")
        raise
    data = r.read()
    if r.headers.get("Content-Encoding") == "gzip":
        data = gzip.GzipFile(fileobj=io.BytesIO(data)).read()
    return data

def is_dicom(b):
    return len(b) > 132 and b[128:132] == b"DICM"

def main():
    cookie = load_cookie()
    rows = [l.split("\t") for l in open(MANIFEST).read().splitlines() if l.strip()]
    print(f"{len(rows)} instances to fetch -> ./{OUTDIR}/")
    ok = skip = 0
    for i, (series, obj) in enumerate(rows, 1):
        d = os.path.join(OUTDIR, series)
        os.makedirs(d, exist_ok=True)
        path = os.path.join(d, obj + ".dcm")
        if os.path.exists(path) and os.path.getsize(path) > 132:
            skip += 1
            print(f"  [{i}/{len(rows)}] SKIP {obj} (already downloaded)")
            continue
        for attempt in range(1, RETRIES + 1):
            try:
                data = fetch(cookie, series, obj)
                if not is_dicom(data):
                    raise ValueError(f"not a DICOM object ({len(data)} bytes)")
                with open(path, "wb") as f:
                    f.write(data)
                ok += 1
                print(f"  [{i}/{len(rows)}] OK   {obj} ({len(data)} bytes)")
                break
            except SystemExit:
                raise
            except Exception as e:
                if attempt == RETRIES:
                    print(f"  [{i}/{len(rows)}] FAIL {obj}: {e}")
                else:
                    print(f"  [{i}/{len(rows)}] retry {attempt}/{RETRIES} {obj}: {e}")
                    time.sleep(1.5 * attempt)
        time.sleep(SLEEP)
    print(f"\nDone. downloaded={ok} skipped(existing)={skip}  into ./{OUTDIR}/")
    print("Next: dcm2niix -z y -o ./nifti ./dicom")

if __name__ == "__main__":
    main()
