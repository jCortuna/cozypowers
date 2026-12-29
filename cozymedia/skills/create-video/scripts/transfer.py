#!/usr/bin/env python3
"""Runs in Claude's code sandbox. Moves files to and from a Colab runtime.

  python transfer.py --url URL --token-file FILE upload LOCAL=REMOTE_NAME [...]
  python transfer.py --url URL --token-file FILE download --out DIR REMOTE_PATH [...]

URL is connectionInfo.url from get_runtime; FILE holds connectionInfo.token, so
the token never appears in printed output. Uploads land in /content/create-video/in/.
Requires the sandbox to allow *.colab.dev.
"""
import argparse, base64, json, os, sys, urllib.error, urllib.parse, urllib.request

IN_DIR = "/content/create-video/in"


def call(a, method, path, body=None):
    headers = {"X-Colab-Runtime-Proxy-Token": open(a.token_file).read().strip()}
    if body is not None:
        body = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(a.url.rstrip("/") + urllib.parse.quote(path),
                                 data=body, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def upload(a, item):
    local, name = item.rsplit("=", 1)
    data = base64.b64encode(open(local, "rb").read()).decode()
    remote = f"{IN_DIR}/{os.path.basename(name)}"
    call(a, "PUT", "/api/contents" + remote,
         {"type": "file", "format": "base64", "content": data})
    return remote


def download(a, remote):
    data = call(a, "GET", "/files" + remote)
    if not (data.startswith(b"\x89PNG") or data[4:8] == b"ftyp"):
        raise ValueError(f"not a PNG or MP4 ({len(data)} bytes)")
    os.makedirs(a.out, exist_ok=True)
    dest = os.path.join(a.out, os.path.basename(remote))
    with open(dest, "wb") as f:
        f.write(data)
    return dest


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--token-file", required=True)
    sub = ap.add_subparsers(dest="cmd", required=True)
    up = sub.add_parser("upload")
    up.add_argument("items", nargs="+")
    down = sub.add_parser("download")
    down.add_argument("--out", required=True)
    down.add_argument("items", nargs="+")
    a = ap.parse_args()
    failed = 0
    for item in a.items:
        try:
            print("OK  ", (upload if a.cmd == "upload" else download)(a, item))
        except urllib.error.HTTPError as e:
            failed += 1
            print(f"FAIL {item}: HTTP {e.code} (401/403: call get_runtime for a fresh token)")
        except Exception as e:
            failed += 1
            print(f"FAIL {item}: {type(e).__name__}: {e}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
