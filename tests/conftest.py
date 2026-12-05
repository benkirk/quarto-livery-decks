"""The engine's tests' shared harness (`make test`; `python3 -m pytest -q tests`).

pytest.ini puts _extensions/engine on the path, so a test imports the engine's tools by name
(`import livery_build`, `from pptx_steps import svg_fallback`) as the tools import each other.
Here: ROOT and ENGINE; `livery`, a test argument that runs the test once per bundled livery, named
by it; `run`, the livery command as a subprocess; `pandoc_exe`, pandoc's path; `lua_common`,
engine-common.lua's functions on markdown under `pandoc lua` with a `quarto` shim; `slide_layout_shim`,
the pptx filter as a `--lua-filter` for plain pandoc; `pandoc_deck`,
a pptx pandoc writes from markdown, as its zip parts; `run_steps`, pptx steps (or the driver) on a
deck under a livery; `tmp_livery`, a bundled livery copied with one top-level block replaced and
built; `flavor`, a livery extending a bundled one; `flat`, a slide's shapes with the ones in groups;
`title_ph`, a master's title placeholder; `bare_env`, the environment without the livery and plot
variables. The rules that keep the
suite parallel (`-n auto --dist loadfile`): a test writes only under tmp_path or tmp_path_factory,
never the tree; no os.chdir or os.environ mutation in-process (a subprocess gets its own env=);
expensive setup is a module-scoped fixture, and loadfile keeps a file's tests on one worker.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "_extensions" / "engine"
LIVERIES = sorted(p.parent for p in (ROOT / "liveries").glob("*/livery.yml"))
LIVERY_PY = ENGINE / "livery.py"

# what a harness run under `pandoc lua` needs of Quarto: its log (each warning a line on stderr,
# which lua_common returns) and its json; C the engine-common.lua module (arg[1])
LUA_SHIM = r"""
quarto = { log = { warning = function(s) io.stderr:write("WARNING: " .. s .. "\n") end }, json = { decode = pandoc.json.decode } }
local C = dofile(arg[1])
"""


def pytest_generate_tests(metafunc):
    if "livery" in metafunc.fixturenames:
        metafunc.parametrize("livery", LIVERIES, ids=[d.name for d in LIVERIES])


def run(*args, **kw):
    """The livery command on args, captured."""
    return subprocess.run([sys.executable, str(LIVERY_PY), *map(str, args)], capture_output=True, text=True, **kw)


def pandoc_exe():
    """pandoc's path ($QUARTO_PANDOC, else the one on PATH); the test fails without one."""
    exe = os.environ.get("QUARTO_PANDOC") or shutil.which("pandoc")
    if not exe:
        pytest.fail("pandoc not found: set QUARTO_PANDOC or source etc/config_env.sh")
    return exe


def slide_layout_shim(tmp: Path) -> Path:
    """slide-layout.lua under plain pandoc, as `--lua-filter <this>` for pandoc_deck: a `quarto` shim
    (the format test, the log, json), its own path (engine-common.lua beside it), written into tmp.
    A deck without `livery:` gets the bundled ncar; name the livery a test builds."""
    shim = tmp / "slide-layout-shim.lua"
    shim.write_text(
        'quarto = { doc = { is_format = function(f) return f == "pptx" end },\n'
        '           log = { warning = function(s) io.stderr:write("WARNING: " .. s .. "\\n") end },\n'
        '           json = { decode = pandoc.json.decode } }\n'
        f'PANDOC_SCRIPT_FILE = "{ENGINE / "slide-layout.lua"}"\n'
        'dofile(PANDOC_SCRIPT_FILE)\n')
    return shim


def reveal_shim(tmp: Path, include: bool = False) -> Path:
    """engine-revealjs.lua under plain pandoc, as `--lua-filter <this>`: the `quarto` it calls (the
    dependency and header text are Quarto's to place, so they go nowhere, or with include to stderr as
    `INCLUDE <where> <text>` lines; its json gives nil for null, as Quarto's does), written into tmp."""
    include_text = ('function(w, t) io.stderr:write("INCLUDE " .. w .. " " .. t .. "\\n") end' if include
                    else "function() end")
    shim = tmp / "reveal-shim.lua"
    shim.write_text(f"""
local function nonull(v)
  if v == pandoc.json.null then return nil end
  if type(v) == "table" then for k, x in pairs(v) do v[k] = nonull(x) end end
  return v
end
quarto = {{ utils = {{ resolve_path = function(p) return "{ENGINE}/" .. p end }},
           doc = {{ is_format = function(f) return f == "revealjs" or f == "html" end,
                   add_html_dependency = function() end, include_text = {include_text} }},
           log = {{ warning = function(s) io.stderr:write("WARNING: " .. s .. "\\n") end }},
           json = {{ decode = function(s) return nonull(pandoc.json.decode(s, false)) end }} }}
PANDOC_SCRIPT_FILE = "{ENGINE}/engine-revealjs.lua"
dofile(PANDOC_SCRIPT_FILE)
""")
    return shim


def lua_common(tmp_path, body, md, *args):
    """engine-common.lua's functions on md: body a Lua script run after LUA_SHIM under `pandoc lua`
    (C the module, args its arg[2] on), md on its stdin. (its stdout, the warnings it logged)."""
    script = tmp_path / "harness.lua"
    script.write_text(LUA_SHIM + body)
    r = subprocess.run([pandoc_exe(), "lua", str(script), str(ENGINE / "engine-common.lua"), *args],
                       input=md, text=True, capture_output=True, check=True)
    return r.stdout, [w[len("WARNING: "):] for w in r.stderr.splitlines() if w.startswith("WARNING: ")]


def run_steps(pptx: Path, steps, livery_dir: Path):
    """pptx_steps modules by name (in order, as the driver runs them; None: the driver, pptx_post.py)
    on pptx in place, in a subprocess under LIVERY_DIR=livery_dir: the run, asserted to succeed."""
    if steps is None:
        cmd = [str(ENGINE / "pptx_post.py"), str(pptx)]
    else:
        calls = "; ".join(f"{s}.run(prs, p)" for s in steps)
        cmd = ["-c", "import sys\nfrom pathlib import Path\nfrom pptx import Presentation\n"
                     f"from pptx_steps import {', '.join(steps)}\n"
                     f"p = Path(sys.argv[1]); prs = Presentation(p); {calls}; prs.save(p)\n", str(pptx)]
    env = {**os.environ, "LIVERY_DIR": str(livery_dir), "PYTHONPATH": str(ENGINE)}
    r = subprocess.run([sys.executable, *cmd], env=env, cwd=pptx.parent, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return r


def title_ph(master):
    """A slide master's (or layout's) title placeholder."""
    return next(s for s in master.placeholders if s.placeholder_format.type == 1)


def bare_env():
    """os.environ without LIVERY_DIR, PYTHONPATH and MATPLOTLIBRC (a subprocess's env= that finds no livery)."""
    return {k: v for k, v in os.environ.items() if k not in ("LIVERY_DIR", "PYTHONPATH", "MATPLOTLIBRC")}


def make_deck(d, *args, dry=False, **env):
    """make in the deck directory d (`-n` under dry), on bare_env() less QUARTO_DECKS and MAKEFLAGS (a
    new-deck Makefile reads the first, an outer make exports the second), env= over it."""
    e = {k: v for k, v in bare_env().items() if k not in ("QUARTO_DECKS", "MAKEFLAGS")}
    return subprocess.run(["make", *(["-n"] if dry else []), "-C", str(d), *args], capture_output=True, text=True, env={**e, **env})


def one_line(text):
    """make's output as one line: its `\\`-continuations joined, the white space collapsed."""
    return " ".join(text.replace("\\\n", " ").split())


def flat(shapes):
    """Every shape, the ones in groups too (a card, a lead, a strip is a group of its shapes)."""
    for sh in shapes:
        yield sh
        if sh.shape_type == 6:   # a group
            yield from flat(sh.shapes)



def css_url(css: str, prop: str) -> str:
    """The file a livery.css custom property names, through the var()s it passes (a mark's property
    names its file's --engine-file-<slug>, declared once: livery_build.css_files_once())."""
    m = re.search(rf"--{re.escape(prop)}: ([^;]+);", css)
    assert m, f"--{prop} not in the css"
    v = m.group(1).strip()
    if (u := re.fullmatch(r'url\("([^"]+)"\)', v)):
        return u.group(1)
    if (r := re.fullmatch(r"var\(--([\w-]+)\)", v)):
        return css_url(css, r.group(1))
    raise AssertionError(f"--{prop}: {v} names no file")

@pytest.fixture(scope="session")
def pandoc_deck():
    """render(tmp, md, name, *args): the pptx pandoc writes from md (its images relative to tmp; args
    pandoc's own options), as its zip parts."""
    pandoc = pandoc_exe()

    def render(tmp: Path, md: str, name: str, *args: str) -> dict[str, bytes]:
        out = tmp / name
        subprocess.run([pandoc, *args, "-o", str(out)], input=md, text=True, cwd=tmp, check=True)
        with zipfile.ZipFile(out) as z:
            return {i.filename: z.read(i.filename) for i in z.infolist()}

    return render


@pytest.fixture(scope="session")
def tmp_livery():
    """make(tmp, block, name="ncar", key="boxes"): the livery copied into tmp/liveries/<name> with a
    top-level key: block (its indented lines) in place of its own, built: (return code, stderr,
    livery.json or None)."""
    def make(tmp: Path, block: str, name: str = "ncar", key: str = "boxes"):
        d = tmp / "liveries" / name
        shutil.copytree(ROOT / "liveries" / name, d, ignore=shutil.ignore_patterns("build", "*.pptx", "reference"))
        y = d / "livery.yml"
        text = re.sub(rf"\n{key}:.*?\n\n", "\n", y.read_text(), flags=re.S)   # the livery's own block out
        y.write_text(text.replace("\npptx:", f"\n{key}:\n{block}\npptx:", 1))
        r = run("build", d)
        j = json.loads((d / "build" / "livery.json").read_text()) if r.returncode == 0 else None
        return r.returncode, r.stderr, j

    return make


def flavor(tmp: Path, name: str, knobs: str, parent: str = "ncar") -> Path:
    """A livery name extending the bundled parent (linked beside it in tmp) with the given livery.yml
    body, unbuilt: its directory."""
    tmp.mkdir(parents=True, exist_ok=True)
    if not (tmp / parent).exists():
        (tmp / parent).symlink_to(ROOT / "liveries" / parent)
    d = tmp / name
    d.mkdir()
    (d / "_brand.yml").write_text("{}\n")
    (d / "livery.yml").write_text(f"schema: 1\nname: {name}\nextends: {parent}\n{knobs}")
    (d / "template.pptx").write_text("")   # resolve() only warns without one
    return d
