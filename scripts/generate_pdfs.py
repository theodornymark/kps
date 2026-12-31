"""Generate A4 PDFs from the exact Jekyll-built HTML, before Pages deployment."""
import functools
import http.server
import json
import os
import pathlib
import sys
import tempfile
import threading
import zipfile
from urllib.parse import unquote, urlsplit

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

root = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
manifest = json.loads((root / "pdf-manifest.json").read_text(encoding="utf-8"))
base = manifest["baseurl"].rstrip("/")
origin = manifest.get("origin", "").rstrip("/")
downloads = root / "downloads"
downloads.mkdir(exist_ok=True)

def output_path(url):
    path = unquote(urlsplit(url).path)
    if base and not path.startswith(base + "/"):
        raise ValueError(f"Unexpected base path: {url}")
    dest = (root / path[len(base):].lstrip("/")).resolve()
    if not dest.is_relative_to(root):
        raise ValueError(f"Path outside site: {url}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    return dest

def render(page, address, dest):
    bad = []
    def check(response):
        if response.status >= 400 and response.url.startswith(address.split("/", 3)[0] + "//" + address.split("/")[2]):
            bad.append(f"{response.status} {response.url}")
    page.on("response", check)
    try:
        response = page.goto(address, wait_until="networkidle", timeout=60000)
        if response is None or not response.ok:
            raise RuntimeError(f"Unable to load {address}")
        page.evaluate("document.fonts.ready")
        page.evaluate("""async () => {
          await Promise.all([...document.images].map(img => {
            img.loading = 'eager';
            return img.decode();
          }));
        }""")
        if bad:
            raise RuntimeError("Missing local assets: " + str(bad))
        # Make links in downloadable documents point to the public site, not localhost.
        if origin:
            page.evaluate("""origin => {
              for (const a of document.querySelectorAll('a[href]')) {
                const raw = a.getAttribute('href');
                if (!raw || raw.startsWith('#')) continue;
                const u = new URL(a.href);
                if (u.origin === location.origin) a.href = origin + u.pathname + u.search + u.hash;
              }
            }""", origin)
        page.pdf(
            path=str(dest), format="A4", prefer_css_page_size=True,
            print_background=True, display_header_footer=True,
            header_template='<span></span>',
            footer_template='<div style="width:100%;text-align:center;font-family:serif;font-size:9px;color:#444"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
        )
        reader = PdfReader(dest)
        if not reader.pages:
            raise RuntimeError(f"Empty PDF: {dest}")
        for p in reader.pages:
            if abs(float(p.mediabox.width) - 595.28) > 3 or abs(float(p.mediabox.height) - 841.89) > 3:
                raise RuntimeError(f"Not A4: {dest}")
        print(f"{dest.relative_to(root)}: {len(reader.pages)} page(s)")
    finally:
        page.remove_listener("response", check)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with tempfile.TemporaryDirectory() as temp:
    webdir = pathlib.Path(temp)
    if base:
        mount = webdir / base.lstrip("/")
        mount.parent.mkdir(parents=True, exist_ok=True)
        mount.symlink_to(root, target_is_directory=True)
    else:
        webdir = root
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(webdir)))
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    host = f"http://127.0.0.1:{server.server_port}"
    files = []
    try:
        with sync_playwright() as pw:
            args = {"headless": True}
            if os.environ.get("CHROMIUM_PATH"):
                args["executable_path"] = os.environ["CHROMIUM_PATH"]
            browser = pw.chromium.launch(**args)
            page = browser.new_page()
            for item in manifest["posts"]:
                destination = output_path(item["pdf"])
                render(page, host + item["url"], destination)
                files.append(destination)
            render(page, host + manifest["compendium"], downloads / "kps-kompendium.pdf")
            browser.close()
        with zipfile.ZipFile(downloads / "kps-artikler.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for dest in files:
                # Keep the article path to avoid collisions between identical slugs.
                z.write(dest, dest.relative_to(root))
        with zipfile.ZipFile(downloads / "kps-artikler.zip") as z:
            assert len(z.namelist()) == len(files) and z.testzip() is None
        print(f"OK: {len(files)} individual PDFs, one compendium and one ZIP.")
    finally:
        server.shutdown()
        server.server_close()
