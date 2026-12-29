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

build.build()
out = build.OUT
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
            assert a.get("src") == "/static/blog.js"
        for name in ("href", "src", "action"):
            if name not in a:
                continue
            target = urlsplit(urljoin(path, a[name]))
            if target.netloc:
                assert target.scheme in ("http", "https") and tag == "a", (path, tag, a[name])
                assert target.hostname != "elizaolarean.com", (path, target)
                continue
            assert not target.scheme
            if target.path.startswith("/static/"):
                assets.add(unquote(target.path[1:]))
            else:
                links[path].append((target.path, target.fragment))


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
print(f"OK. {len(links)} routes, {sum(map(len, links.values()))} local references, "
      f"{len(assets)} linked assets, {len(build.posts)} article records.")
