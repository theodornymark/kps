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
from pypdf import PdfReader, PdfWriter


root = pathlib.Path(
    sys.argv[1] if len(sys.argv) > 1 else "_site"
).resolve()

manifest = json.loads(
    (root / "pdf-manifest.json").read_text(encoding="utf-8")
)

base = (manifest.get("baseurl") or "").rstrip("/")
origin = (manifest.get("origin") or "").rstrip("/")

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


def render(page, address, dest, cover_links=None):
    response = page.goto(
        address,
        wait_until="networkidle",
        timeout=60000
    )

    if response is None or not response.ok:
        raise RuntimeError(f"Unable to load {address}")

    if cover_links is not None:
        page.evaluate(
            """links => {
                document.querySelectorAll(
                    '.collected-article'
                ).forEach(el => el.remove());

                document.querySelectorAll(
                    '.cover ol li'
                ).forEach((li, index) => {
                    if (!links[index]) {
                        li.remove();
                    } else {
                        const a = li.querySelector('a');
                        if (a) a.href = links[index];
                    }
                });
            }""",
            cover_links
        )

    page.evaluate("document.fonts.ready")

    page.evaluate("""async () => {
        await Promise.all(
            [...document.images].map(img => {
                img.loading = 'eager';
                return img.decode();
            })
        );
    }""")

    if origin:
        page.evaluate("""origin => {
            for (const a of document.querySelectorAll('a[href]')) {
                const raw = a.getAttribute('href');

                if (!raw || raw.startsWith('#')) continue;

                const u = new URL(a.href);

                if (u.origin === location.origin) {
                    a.href = origin + u.pathname + u.search + u.hash;
                }
            }
        }""", origin)

    page.pdf(
        path=str(dest),
        format="A4",
        prefer_css_page_size=True,
        print_background=True,
        display_header_footer=True,
        header_template="<span></span>",
        footer_template=(
            '<div style="width:100%;text-align:center;'
            'font-family:serif;font-size:9px;color:#444">'
            '<span class="pageNumber"></span> / '
            '<span class="totalPages"></span></div>'
        )
    )

    if not PdfReader(dest).pages:
        raise RuntimeError(f"Empty PDF: {dest}")

    print(f"Generated: {dest.name}")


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

    server = http.server.ThreadingHTTPServer(
        ("127.0.0.1", 0),
        functools.partial(
            QuietHandler,
            directory=str(webdir)
        )
    )

    worker = threading.Thread(
        target=server.serve_forever,
        daemon=True
    )

    worker.start()

    host = f"http://127.0.0.1:{server.server_port}"

    files = []
    cover_links = []

    try:

        with sync_playwright() as pw:

            args = {"headless": True}

            if os.environ.get("CHROMIUM_PATH"):
                args["executable_path"] = os.environ["CHROMIUM_PATH"]

            browser = pw.chromium.launch(**args)
            page = browser.new_page()

            # Publications in chronological order
            for item in reversed(manifest["posts"]):

                originals = item.get("originals") or []

                # Use original uploaded PDFs
                if originals:

                    for pdf in originals:

                        source = output_path(pdf)

                        if not source.is_file():
                            raise FileNotFoundError(source)

                        if not PdfReader(source).pages:
                            raise RuntimeError(f"Empty PDF: {source}")

                        files.append(source)

                        print(f"Original PDF: {source.name}")

                    cover_links.append(item["url"])

                # Generate PDF only when appropriate
                elif item.get("generate", True):

                    destination = output_path(item["pdf"])

                    render(
                        page,
                        host + item["url"],
                        destination
                    )

                    files.append(destination)
                    cover_links.append(item["url"])

                else:

                    print(f"Skipped: {item['title']}")
                    cover_links.append(None)

            # Generate the compendium cover
            cover = pathlib.Path(temp) / "cover.pdf"

            render(
                page,
                host + manifest["compendium"],
                cover,
                cover_links=cover_links
            )

            browser.close()

        # Merge cover and publications
        writer = PdfWriter()

        writer.append(str(cover))

        for pdf in files:
            writer.append(str(pdf))

        writer.write(
            str(downloads / "kps-kompendium.pdf")
        )

        writer.close()

        # Create ZIP with all individual PDF files
        unique_files = list(dict.fromkeys(files))

        with zipfile.ZipFile(
            downloads / "kps-artikler.zip",
            "w",
            zipfile.ZIP_DEFLATED
        ) as archive:

            for pdf in unique_files:

                archive.write(
                    pdf,
                    pdf.relative_to(root)
                )

        print(
            f"OK: {len(unique_files)} PDFs, "
            "one compendium and one ZIP."
        )

    finally:
        server.shutdown()
        server.server_close()
