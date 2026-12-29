#!/usr/bin/env python3
"""Runs in Claude's code sandbox. Downloads images from a Colab runtime.

Usage:
  python fetch_images.py --url RUNTIME_URL --token-file TOKEN_FILE --out OUT_DIR PATH [PATH ...]

RUNTIME_URL is connectionInfo.url from get_runtime; TOKEN_FILE holds
connectionInfo.token (write it to a file so it never appears in printed output).
Each PATH is an absolute path on the runtime, e.g. /content/create-image/icons/sword_123.png.
Requires the sandbox to allow *.colab.dev.
"""
import argparse, os, sys, urllib.request, urllib.error


def fetch(url, token, remote_path):
    full = url.rstrip("/") + "/files" + remote_path
    req = urllib.request.Request(full, headers={"X-Colab-Runtime-Proxy-Token": token})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.status, r.headers.get("content-type", ""), r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--token-file", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()

    token = open(a.token_file).read().strip()
    os.makedirs(a.out, exist_ok=True)
    ok = 0
    for p in a.paths:
        dest = os.path.join(a.out, os.path.basename(p))
        try:
            status, ctype, data = fetch(a.url, token, p)
            if not data.startswith(b"\x89PNG"):
                print(f"FAIL {p}: HTTP {status}, not a PNG ({ctype}, {len(data)} bytes)")
                continue
            open(dest, "wb").write(data)
            ok += 1
            print(f"OK   {dest}  ({len(data)//1024} KB)")
        except urllib.error.HTTPError as e:
            print(f"FAIL {p}: HTTP {e.code} (401/403 = token expired: call get_runtime again)")
        except Exception as e:
            print(f"FAIL {p}: {type(e).__name__}: {e}")
    print(f"{ok}/{len(a.paths)} downloaded")
    sys.exit(0 if ok == len(a.paths) else 1)


if __name__ == "__main__":
    main()
