"""Public UI smoke test through real HTTP, CSP, fetch and native WebCrypto."""
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

root = Path(__file__).resolve().parents[1] / "site"

@contextmanager
def http_site():
    with ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=root)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/"
        finally:
            server.shutdown()
            thread.join()

with http_site() as url, sync_playwright() as pw:
    binary = os.environ.get("CHROMIUM_PATH")
    options = {"executable_path": binary} if binary else {}
    browser = pw.chromium.launch(chromium_sandbox=True, **options)
    for width in (390, 768, 1440):
        page = browser.new_page(viewport={"width": width, "height": 900})
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(url)
        assert page.evaluate("Boolean(crypto.subtle)")
        reference = page.get_by_role("button", name="Reference results")
        reference.focus()
        page.keyboard.press("Enter")
        expect(page.locator("#score")).to_have_text("100%")
        expect(reference).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".case")).to_have_count(8)
        page.get_by_role("button", name="Unsafe control results").click()
        expect(page.locator("#score")).to_have_text("12.5%")
        page.get_by_role("button", name="Verify receipt").click()
        expect(page.locator("#verification")).to_contain_text("Hash matches")
        page.get_by_role("button", name="Try a tampered copy").click()
        expect(page.locator("#verification")).to_contain_text("Tampered copy rejected")
        page.get_by_role("button", name="Verify receipt").click()
        expect(page.locator("#verification")).to_contain_text("Hash matches")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.close()
    browser.close()
    print("PASS: public demo with native WebCrypto on phone, tablet and desktop viewports.")
