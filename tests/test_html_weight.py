"""html_weight.py, what a self-contained deck weighs and where (#184): a payload inlined twice and an
@font-face nothing names fail --strict, a file over --budget fails, a clean one passes."""

import base64
import subprocess
import sys

from conftest import ROOT

TOOL = ROOT / "common" / "utils" / "html_weight.py"


def css_link(css: str) -> str:
    return '<link href="data:text/css,' + "".join(chr(b) if chr(b).isalnum() else f"%{b:02X}" for b in css.encode()) + '" rel="stylesheet">'


def weigh(tmp_path, html, *args):
    p = tmp_path / "deck.html"
    p.write_text(html)
    return subprocess.run([sys.executable, str(TOOL), str(p), *args], capture_output=True, text=True)


LOGO = base64.b64encode(b"\x89PNG" + bytes(4000)).decode()
FONT = base64.b64encode(bytes(3000)).decode()


def test_clean(tmp_path):
    css = (f"@font-face {{ font-family: 'Poppins'; src: url(data:font/woff2;base64,{FONT}); }}"
           f" html:root {{ --engine-file-logo: url(data:image/png;base64,{LOGO}); }} .reveal {{ font-family: Poppins; }}")
    r = weigh(tmp_path, f"<html><head>{css_link(css)}</head><body><script>var s = 'data:x';</script></body></html>", "--strict")
    assert r.returncode == 0, r.stdout
    assert "image/png (in a stylesheet)" in r.stdout and "font/woff2 (in a stylesheet)" in r.stdout, r.stdout


def test_strict(tmp_path):
    css = (f"@font-face {{ font-family: 'Source Sans Pro'; src: url(data:font/ttf;base64,{FONT}); }}"
           f" .a {{ background: url(data:image/png;base64,{LOGO}); }} .b {{ background: url(data:image/png;base64,{LOGO}); }}")
    r = weigh(tmp_path, f"<html><head>{css_link(css)}</head></html>", "--strict")
    assert r.returncode == 1
    assert "inlined 2 times: image/png" in r.stdout and "an @font-face nothing names: Source Sans Pro" in r.stdout, r.stdout
    assert weigh(tmp_path, f"<html><head>{css_link(css)}</head></html>").returncode == 0, "a report without --strict"


def test_budget(tmp_path):
    r = weigh(tmp_path, "<html>" + "x" * 20000 + "</html>", "--budget", "0.01")
    assert r.returncode == 1 and "over the budget" in r.stdout, r.stdout
