"""Offline integrity check. Run from the repository with python3 tests/check.py."""
from collections import defaultdict
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit, unquote

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build

pages_mode = "--pages" in sys.argv
build.build(pages_mode)
out = build.PAGES_OUT if pages_mode else build.OUT
prefix = "/" + build.PROJECT if pages_mode else ""
ids = defaultdict(set)
links = defaultdict(list)
assets = set()


class Check(HTMLParser):
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            assert a["id"] not in ids[path], (path, "duplicate", a["id"])
            ids[path].add(a["id"])
        assert tag not in {"iframe", "object", "embed"}, (path, tag)
        assert not any(key.startswith("on") for key in a), (path, tag)
        if tag == "script":
            expected_scripts = {prefix + "/static/blog.js"}
            if build.GIFT_ENABLED and path in build.HOME.values():
                expected_scripts.add(prefix + "/static/gift.js")
            assert urljoin(prefix + path, a["src"]) in expected_scripts
        if tag == "meta" and a.get("http-equiv") == "refresh":
            assert a["content"].startswith("0;url=")
            redirect = a["content"][6:]
            assert urljoin(prefix + path, redirect) == prefix + build.ALIASES[path]
            assert urljoin(path, redirect) == build.ALIASES[path]
        for name in ("href", "src", "action"):
            if name not in a:
                continue
            target = urlsplit(urljoin(prefix + path, a[name]))
            if target.netloc:
                assert target.scheme in ("http", "https") and tag == "a", (path, tag, a[name])
                assert target.hostname != "elizaolarean.com", (path, target)
                continue
            assert not target.scheme
            assert not a[name].startswith("/"), (path, a[name])
            assert urlsplit(urljoin(path, a[name])).path == target.path[len(prefix):]
            assert target.path.startswith(prefix + "/"), (path, a[name])
            local = target.path[len(prefix):]
            if local.startswith("/static/"):
                assets.add(unquote(local[1:]))
            else:
                links[path].append((local, target.fragment))


for f in out.rglob("index.html"):
    path = "/" + f.relative_to(out).as_posix().removesuffix("index.html")
    Check().feed(f.read_text(encoding="utf8"))
for p, refs in links.items():
    for url, fragment in refs:
        assert url in links, (p, "missing", url)
        assert not fragment or fragment in ids[url], (p, url, fragment)
for item in re.findall(r"url\(([^)]+)\)", (out / "static/style.css").read_text()):
    assets.add("static/" + item)
for item in assets:
    assert (out / item).is_file(), item
for image in build.photos.values():
    assert sha256((out / "static" / image["file"]).read_bytes()).hexdigest() == image["sha256"]
for slug, post in build.posts.items():
    assert bool(post.get("body")) != bool(post.get("partial"))
    if post.get("partial"):
        assert post["excerpt"]
    if post.get("translation"):
        other = build.posts[post["translation"]]
        assert other["translation"] == slug and other["lang"] != post["lang"]
    assert re.search(r"/web/\d{14}id_/", post["source"])
todo = ["/"]
seen = set()
while todo:
    url = todo.pop()
    if url in seen:
        continue
    seen.add(url)
    todo.extend(k for k, anchor in links[url])
assert set(build.posts) <= seen
orphans = set(links) - seen - build.ALIASES.keys()
assert not orphans, sorted(orphans)
if pages_mode:
    expected = {"static/" + name for name in build.site_assets()} | {".nojekyll"}
    routes = (set(build.pages) | set(build.posts) | set(build.ARCHIVE.values()) |
              set(build.categories) | set(build.ALIASES) | {"/south-america/"})
    assert routes == set(links)
    expected.update(u.lstrip("/") + "index.html" for u in routes)
    actual = {f.relative_to(out).as_posix() for f in out.rglob("*") if f.is_file()}
    assert expected == actual, expected ^ actual
    assert not any(f.is_symlink() for f in out.rglob("*"))
    for f in out.rglob("index.html"):
        html = f.read_text(encoding="utf8")
        assert not re.search(r"[?&]claim=|/recovery/|/workspace/|/content/|file://", html), f
print(f"OK. {len(links)} routes, {sum(map(len, links.values()))} local references, "
      f"{len(assets)} linked assets, {len(build.posts)} article records.")
