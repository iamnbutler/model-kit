"""Upload changed gallery files from a GitHub Actions push to main."""

import hashlib
import json
import os
import subprocess
import sys
import time
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SITE = "https://model-kit.nate.rip"
ENDPOINT = SITE + "/_publish"
BLOCK = 32 * 1024 * 1024


def pack(root, previous, upload, available=None):
    """Map paths to [file SHA-256, size, offset, block SHA-256, ...]."""
    # A retry can pick up blocks uploaded before a branch change or network failure.
    stored = set(available) if available is not None else {key for entry in previous.values() for key in entry[3:]}
    known = {entry[0]: entry for entry in previous.values() if stored.issuperset(entry[3:])}
    files, pending, batch = {}, [], bytearray()

    def send(data):
        key = hashlib.sha256(data).hexdigest()
        if key not in stored:
            upload(key, data)
            stored.add(key)
        return key

    def flush():
        if pending:
            key = send(bytes(batch))
            for entry in pending:
                entry.append(key)
            pending.clear()
            batch.clear()

    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError("Unexpected link in gallery export")
        if path.is_dir():
            continue
        with path.open("rb") as stream:
            digest = hashlib.sha256()
            for part in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(part)
            size, sha = stream.tell(), digest.hexdigest()
            if sha not in known:
                stream.seek(0)
                if size > BLOCK:
                    # Large ZIPs have their own blocks so ranges can skip ahead.
                    keys = [send(data) for data in iter(lambda: stream.read(BLOCK), b"")]
                    known[sha] = [sha, size, 0, *keys]
                else:
                    if len(batch) + size > BLOCK:
                        flush()
                    known[sha] = [sha, size, len(batch)]
                    pending.append(known[sha])
                    batch.extend(stream.read())
            files["/" + path.relative_to(root).as_posix()] = known[sha]
    flush()
    return files


def request(url, token=None, method="GET", data=None):
    req = Request(url, data=data, method=method)
    req.add_header("User-Agent", "Model-Kit-Publisher/1.0 (+https://github.com/iamnbutler/model-kit)")
    if data is not None:
        req.add_header("Content-Type", "application/json" if method == "POST" else "application/octet-stream")
    if token:
        req.add_unredirected_header("Authorization", "Bearer " + token)
    with urlopen(req, timeout=120) as response:
        return response.read()


class Publisher:
    token = None
    refresh = 0

    def call(self, method, path="", data=None):
        for attempt in range(5):
            try:
                if time.monotonic() >= self.refresh:
                    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"] + "&" + urlencode({"audience": ENDPOINT})
                    raw = request(url, os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"])
                    self.token = json.loads(raw)["value"]
                    self.refresh = time.monotonic() + 120
                if method == "POST":
                    # Check the branch immediately before every activation, including retries.
                    ref = subprocess.check_output(["git", "ls-remote", "--exit-code", "origin", "refs/heads/main"])
                    if ref.split()[0].decode() != os.environ["GITHUB_SHA"]:
                        return None
                return request(ENDPOINT + path, self.token, method, data)
            except (OSError, HTTPException, subprocess.CalledProcessError) as error:
                if isinstance(error, HTTPError):
                    if error.code == 401:
                        self.refresh = 0
                    elif error.code < 500 and error.code not in (408, 429):
                        raise RuntimeError(f"{method} failed (HTTP {error.code})") from None
                if attempt == 4:
                    reason = f"HTTP {error.code}" if isinstance(error, HTTPError) else type(error).__name__
                    raise RuntimeError(f"{method} failed after retries ({reason})") from None
                time.sleep(2**attempt)

    def upload(self, key, data):
        self.call("PUT", "/" + key, data)
        print(f"Uploaded {len(data):,} bytes", flush=True)


def main(root):
    sha = os.environ["GITHUB_SHA"]
    if subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip() != sha:
        raise ValueError("Checkout differs from push")
    publisher = Publisher()
    previous = json.loads(publisher.call("GET"))
    files = pack(root, previous["files"], publisher.upload, previous["blocks"])
    payload = json.dumps({"base": previous["sha"], "sha": sha, "files": files}, separators=(",", ":")).encode()
    if publisher.call("POST", data=payload) is None:
        print(f"Skipping {sha} because main has advanced")
        return
    for attempt in range(5):
        try:
            if json.loads(request(SITE + "/version.json"))["sha"] == sha:
                print(f"Verified {sha} live at {SITE} ({len(files):,} files)")
                return
        except (OSError, HTTPException, ValueError, KeyError):
            pass
        time.sleep(2**attempt)
    raise RuntimeError(f"{SITE}/version.json did not confirm {sha}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
