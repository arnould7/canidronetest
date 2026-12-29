"""Makes the test version of canidrone.com.
python3 make_test.py <folder with the site's source> <folder of the test repository>
The test repository keeps the untouched source (to be published later on canidrone.com) and, in docs/, a version built for the test address:
hidden from search engines, "TEST" strip on every page, demo accounts (never the real database), no domain, no ads.txt, no Google proof."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path
src, dst = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
URL = "https://arnould7.github.io/canidronetest/"
skip = shutil.ignore_patterns(".git", ".github", "docs", "__pycache__", "node_modules")
def swap(p, pattern, new):
    t, n = re.subn(pattern, new, p.read_text(encoding="utf-8"))
    assert n == 1, (p, pattern, n)
    p.write_text(t, encoding="utf-8")
with tempfile.TemporaryDirectory() as d:
    w = Path(d) / "site"
    shutil.copytree(src, w, ignore=skip)
    (w / "docs").mkdir()
    swap(w / "data/countries.json", r'"base_url":\s*"https://canidrone\.com/"', f'"base_url": "{URL}"')
    swap(w / "src/config.js", r'supabaseUrl: "[^"]*"', 'supabaseUrl: ""')
    swap(w / "src/config.js", r'supabaseAnonKey: "[^"]*"', 'supabaseAnonKey: ""')
    swap(w / "src/config.js", r"alerts: (true|false)", "alerts: true")
    subprocess.run([sys.executable, "build.py"], cwd=w, check=True)
    out = w / "docs"
    for f in ("CNAME", "ads.txt", "sitemap.xml", "llms.txt", *[p.name for p in out.glob("google*.html")], *[p.name for p in out.glob("*.txt") if re.fullmatch(r"[0-9a-f]{32}", p.stem)]):
        (out / f).unlink(missing_ok=True)
    (out / "robots.txt").write_text("User-agent: *\nAllow: /\n")  # robots must be able to read the "noindex" of each page
    strip = '<div style="position:fixed;left:50%;top:0;transform:translateX(-50%);z-index:99999;background:#b00020;color:#fff;font:700 12px sans-serif;padding:4px 8px;border-radius:0 0 4px 4px;pointer-events:none">TEST</div>'
    for p in out.rglob("*.html"):
        t = p.read_text(encoding="utf-8")
        t = re.sub(r'<meta name="robots"[^>]*>|<meta name="google-adsense-account"[^>]*>', "", t)
        t = t.replace("<head>", '<head><meta name="robots" content="noindex,nofollow">', 1)
        t = t.replace("</body>", strip + "</body>", 1)
        p.write_text(t, encoding="utf-8")
    for p in dst.iterdir():
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    shutil.copytree(src, dst, ignore=skip, dirs_exist_ok=True)
    shutil.copytree(out, dst / "docs", dirs_exist_ok=True)
    shutil.copy(__file__, dst / "make_test.py")
(dst / "README-TEST.md").write_text(f"""# Test version of canidrone.com

Address: {URL}

1. Every change to the site is made here first, in the source files. Then `python3 make_test.py <source> <this folder>` rebuilds `docs/`.
2. Arnould checks the test address and says yes.
3. Only then, the same source (without `docs/`, `make_test.py` and this file) goes to `arnould7/canidrone`, where `python3 build.py` builds the real site. Never copy `docs/` from here to the real site.

Accounts are in demo mode here: nothing touches the real accounts.
""", encoding="utf-8")
