import html
import io
import os
import re
import sys
import tempfile
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

MAX_ZIP = 25 * 1024 * 1024
URL_RE = re.compile(r"^https?://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")


SKIP_PARTS = {"tests", "test", "testing", "examples", "example", "docs", "doc",
              "benchmarks", "scripts", "artwork"}


def library_path(zip_name):
    """Path of a library .py file inside the repo zip, or None to skip it.

    Drops GitHub's top folder (e.g. "click-HEAD/") and a leading "src/", and skips
    tests, examples and docs, so answers come from the library itself and origins
    read like "click/core.py".
    """
    if not zip_name.endswith(".py"):
        return None
    parts = zip_name.split("/")[1:]          # drop "<repo>-HEAD"
    if parts and parts[0] == "src":
        parts = parts[1:]
    if not parts or any(p in ("", ".", "..") for p in parts):
        return None
    name = parts[-1]
    if any(p.lower() in SKIP_PARTS for p in parts[:-1]):
        return None
    if name.startswith("test_") or name.endswith("_test.py") or name == "conftest.py":
        return None
    return "/".join(parts)


def build_page(repo_url):
    m = URL_RE.match(repo_url.strip())
    if not m:
        raise ValueError("Please paste a public URL like https://github.com/pallets/click")
    owner, name = m.groups()

    os.environ.pop("GROQ_API_KEY", None)   # app mode uses template clues only
    os.chdir(tempfile.gettempdir())        # Vercel is read-only except /tmp

    import crossbones, placer, verifier, clues, html_export
    from extractor import extract_symbols

    url = f"https://codeload.github.com/{owner}/{name}/zip/HEAD"
    req = urllib.request.Request(url, headers={"user-agent": "crossbones/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = resp.read(MAX_ZIP + 1)
    if len(data) > MAX_ZIP:
        raise ValueError("Repo is too large for the demo (25 MB limit).")

    work = tempfile.mkdtemp()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        for info in z.infolist():
            rel = library_path(info.filename)
            if rel and info.file_size < 500_000:
                dest = os.path.join(work, *rel.split("/"))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(z.read(info))

    symbols = extract_symbols(work)
    if len(symbols) < 10:
        raise ValueError("Fewer than 10 usable symbols found. Try a bigger Python repo.")

    candidates = crossbones.select_candidates(symbols)
    grid, entries = placer.build_grid(candidates)
    if not entries:
        raise ValueError("Could not build a grid from this repo.")

    symbol_map = {s["answer"]: s for s in symbols}
    clue_map = clues.get_clues(entries, symbol_map)
    failures = verifier.verify_grid(grid, entries, symbol_map, clue_map)
    if failures:
        raise ValueError(f"The verifier rejected {len(failures)} entries, so no puzzle was built.")

    out = os.path.join(tempfile.gettempdir(), "out.html")
    html_export.write_html(grid, entries, clue_map, path=out,
                           repo=f"{owner}/{name}", clue_source="docstring templates")
    with open(out, encoding="utf-8") as f:
        return f.read()


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        repo = parse_qs(urlparse(self.path).query).get("repo", [""])[0]
        try:
            body, status = build_page(repo), 200
        except Exception as err:
            body = f"<body style='background:#070b08;color:#e9e2cc;font-family:Georgia;padding:40px'>" \
                   f"<h2 style='color:#7dff4f;letter-spacing:3px'>The creature would not wake</h2>" \
                   f"<p>{html.escape(str(err))}</p><p><a style='color:#7dff4f' href='/'>Back to the lab</a></p></body>"
            status = 400
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)