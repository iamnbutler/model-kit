"""Read-only loopback server for the gallery and its downloads."""

import errno
import io
import json
import re
import shutil
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

import catalog
import downloads
import search
import undercooked
from catalog import ID, ROOT, glb_path, lookup, preview_path, regular, sidecar

TYPES = {
    ".js": "text/javascript; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".webp": "image/webp",
    ".glb": "model/gltf-binary",
    ".zip": "application/zip",
}


def gallery_rows(**options):
    """Date each entry by its latest committed model, recipe, preview or state change."""
    rows = catalog.load(**options)
    if not (ROOT / ".git").exists() or not shutil.which("git"):
        return rows

    # One newest-first walk for the whole gallery, including files under states/.
    history = subprocess.run(
        ["git", "log", "--first-parent", "--no-renames", "--format=%ct", "--name-status", "--",
         "kit/*/*/metadata.json", "kit/*/*/recipe.json", "kit/*/*/*.glb", "kit/*/*/*.webp"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if history.returncode == 0:
        for line in history.stdout.splitlines():
            if line.isdecimal():
                timestamp = int(line)
            elif "\t" in line:
                _, path = line.split("\t", 1)
                _, _, key, _ = path.split("/", 3)
                if key in rows:
                    rows[key].setdefault("updatedAt", timestamp)
    return rows


def links(row):
    def url(path):
        return "/" + path.relative_to(ROOT).as_posix()

    suffix = "?state=" + row["state"] if row.get("state") else ""
    metadata = url(sidecar(row)) + suffix
    return dict(url=metadata if row["kind"] != "model" else url(glb_path(row)),
                thumbnail=url(preview_path(row)), metadataUrl=metadata,
                packUrl="/api/pack/" + row["id"] + ".zip" + suffix)


def card(row, make_links=links):
    result = dict(row, **make_links(row), aliases=search.aliases(row), featured=search.RANK.get(row["id"], 1000))
    if undercooked.included(row):
        result["collection"] = {"name": "Undercooked", "url": undercooked.URL}
    if row["id"] in search.CATEGORY_RANK:
        result["categoryRank"] = search.CATEGORY_RANK[row["id"]]
    if "states" in row:
        result["states"] = [dict(s, **make_links(v)) for s, v in zip(row["states"], catalog.views(row))]
    return result


def featured(rows, make_links=links):
    picks = [rows[key] for key in search.FEATURED if key in rows and rows[key]["kind"] == "model"]
    return {"rows": [card(row, make_links) for row in picks[:32]],
            "total": sum(r["kind"] == "model" for r in rows.values())}


class Handler(BaseHTTPRequestHandler):
    def log_request(self, *args):
        pass

    def reply(self, suffix, data, name=None):
        file = io.BytesIO(data) if isinstance(data, bytes) else data
        size = file.seek(0, 2)
        file.seek(0)
        self.send_response(200)
        self.send_header("Content-Length", str(size))
        self.send_header("Content-Type", TYPES[suffix])
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        if name:
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.end_headers()
        if self.command != "HEAD":
            shutil.copyfileobj(file, self.wfile)

    def file(self, path):
        with regular(path).open("rb") as stream:
            self.reply(path.suffix, stream)

    def json(self, obj):
        self.reply(".json", json.dumps(obj, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode())

    def route(self):
        port = self.server.server_port
        host = self.headers.get("Host")
        if host not in (f"127.0.0.1:{port}", f"localhost:{port}") or self.headers.get("Origin") not in (
            None, "http://" + host
        ):
            return self.send_error(403)
        path, _, query = self.path.partition("?")
        if path == "/":
            path = "/index.html"
        if re.fullmatch(r"/(index\.html|[a-z]+\.(js|css)|vendor/(three\.js|LICENSE\.txt)|hero/[a-z-]+\.webp)", path):
            return self.file(ROOT / "app" / path[1:])
        if path == "/kit/LICENSE-CC0.txt":
            return self.file(catalog.KIT / "LICENSE-CC0.txt")

        args = parse_qs(query, keep_blank_values=True)
        states = args.get("state", [])
        if len(states) > 1:
            return self.send_error(400)
        state = states[0] if states else None
        rows = self.server.rows
        if path == "/featured.json":
            return self.json(featured(rows))
        if path in ("/catalog.json", "/api/search"):
            rows = self.server.rows = gallery_rows()
            if path == "/catalog.json":
                return self.json([card(row) for row in rows.values()])
            return self.search(rows, args, state)
        if path == "/downloads/model-kit.zip":
            with tempfile.TemporaryFile() as archive:
                downloads.whole_kit(rows, archive)
                return self.reply(".zip", archive, "model-kit.zip")
        if path == undercooked.URL and "inn-tavern" in rows:
            with tempfile.TemporaryFile() as archive:
                undercooked.bundle(rows, archive)
                return self.reply(".zip", archive, "undercooked.zip")
        states = re.fullmatch(rf"/api/states/({ID})", path)
        if states:
            return self.json(card(lookup(rows, states[1], state)))
        pack = re.fullmatch(rf"/api/pack/({ID})\.zip", path)
        if pack:
            row = lookup(rows, pack[1], state)
            name = row["id"] + ("-" + row["state"] if row.get("state") else "")
            return self.reply(".zip", downloads.pack(rows, row), name + ".zip")
        item = re.fullmatch(rf"/kit/(originals|sourced|recipes)/({ID})/"
                            rf"(metadata\.json|recipe\.json|model\.glb|preview\.webp|states/({ID})\.(glb|webp))", path)
        if item:
            scope, key, filename, named, ext = item.groups()
            row = lookup(rows, key, named or state)
            if row["directory"] != scope or (named and (state or not catalog.alternate(row))):
                return self.send_error(404)
            if filename == "preview.webp" or ext == "webp":
                return self.file(preview_path(row))
            if filename == sidecar(row).name:
                if state is not None:
                    return self.reply(".json", downloads.metadata(row))
                return self.file(sidecar(row))
            if filename == "model.glb" or ext == "glb":
                if row["kind"] == "model":
                    return self.file(glb_path(row))
                if not named:
                    return self.reply(".glb", downloads.payload(rows, row))
        self.send_error(404)

    def search(self, rows, args, state):
        def get(key, default=None):
            return args.get(key, [default])[0]

        def number(key):
            return int(get(key)) if get(key) else None

        matches = search.find(rows, get("q", ""), scope=get("scope", "models"),
                              category=get("category"), section=get("section"), tags=args.get("tag", []),
                              materials=args.get("material", []), styles=args.get("style", []),
                              origin=get("origin"), animated=get("animated") == "1", stateful=get("stateful") == "1",
                              state=state, cost=get("cost"), max_bytes=number("max_bytes"),
                              max_triangles=number("max_triangles"), limit=int(get("limit", 24)),
                              offset=int(get("offset", 0)))
        if get("ids") == "1":
            return self.json([r["id"] for r in matches])
        return self.json([card(r) for r in matches])

    def do_GET(self):
        try:
            self.route()
        except (BrokenPipeError, ConnectionResetError):
            pass
        except (ValueError, KeyError, OSError):
            self.send_error(404)

    do_HEAD = do_GET


def serve(port=None):
    if port is not None and not 0 <= port <= 65535:
        raise ValueError("port must be between 0 and 65535")
    try:
        server = ThreadingHTTPServer(("127.0.0.1", 8765 if port is None else port), Handler)
    except OSError as error:
        if port is not None or error.errno != errno.EADDRINUSE:
            raise
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    with server:
        server.rows = gallery_rows()
        print(f"Model Kit   http://127.0.0.1:{server.server_port}/\nPress Ctrl-C to stop.", flush=True)
        server.serve_forever()
