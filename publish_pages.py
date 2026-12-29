"""Check or refresh main, or prepare a standalone gh-pages branch."""
import argparse
import os
import re
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import build

REF = "refs/heads/gh-pages"


def git(*args, cwd=build.ROOT, env=None):
    return subprocess.check_output(["git", *args], cwd=cwd, env=env, text=True).strip()


def main_export(folder, paths, sync):
    """Keep the root publishable while preserving source and recovery records."""
    public = sorted(paths - {".nojekyll"})
    config = (build.ROOT / "_config.yml").read_text(encoding="utf-8")
    if not sync and git("show", ":_config.yml") != config.strip():
        raise RuntimeError("Stage the reviewed _config.yml before checking")
    # Deliberately support only the flat exclusion list used by this repository.
    lines = [s for s in config.splitlines() if s and not s.startswith("#")]
    if lines[:1] != ["exclude:"] or not all(re.fullmatch(r"  - [a-zA-Z0-9_.-]+", s)
                                           for s in lines[1:]):
        raise RuntimeError("Review the Jekyll configuration before publishing")
    excluded = {s[4:] for s in lines[1:]}
    index = {}
    for entry in git("ls-files", "--stage", "-z").rstrip("\0").split("\0"):
        info, path = entry.split("\t", 1)
        mode, oid, stage = info.split()
        if mode not in {"100644", "100755"} or stage != "0" or path == ".nojekyll":
            raise RuntimeError(f"Unsafe entry in Pages tree: {path}")
        if path == "CNAME":
            # Pages manages this file when the owner sets a custom domain.
            if git("show", ":CNAME") != build.PROJECT:
                raise RuntimeError("Review the custom domain before publishing")
            continue
        if path != "_config.yml" and path.split("/")[0] not in excluded:
            index[path] = oid
    if (build.ROOT / ".nojekyll").exists() or any(p.split("/")[0] in excluded for p in public):
        raise RuntimeError("Check root .nojekyll and the Jekyll exclusions")
    unexpected = index.keys() - set(public)
    if unexpected:
        raise RuntimeError(f"Unexpected public files, review before publishing: {sorted(unexpected)}")
    if sync:
        changed = 0
        for path in public:
            if Path(path).name != "index.html":
                continue
            target = build.ROOT / path
            if target.resolve() != target or (target.exists() and path not in index):
                raise RuntimeError(f"Refusing to overwrite an unexpected path: {path}")
            data = (folder / path).read_bytes()
            if not target.exists() or target.read_bytes() != data:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
                changed += 1
        print(f"Updated {changed} pages. Review, stage and run --check-main before pushing.")
        return
    hashes = subprocess.check_output(["git", "hash-object", "--", *public], cwd=folder,
                                     text=True).splitlines()
    different = [p for p, oid in zip(public, hashes, strict=True) if index.get(p) != oid]
    if different:
        raise RuntimeError(f"Missing or outdated files in Git index: {different}")
    print(f"Verified {len(public)} public files in the Git index and checked Jekyll exclusions.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sync-main", action="store_true", help="Refresh generated HTML at the root")
    mode.add_argument("--check-main", action="store_true", help="Verify the staged main export")
    mode.add_argument("--push", action="store_true", help="Update the separate gh-pages branch on origin")
    args = parser.parse_args()
    subprocess.run([sys.executable, "-E", "tests/check.py", "--pages"], cwd=build.ROOT, check=True)
    folder = build.PAGES_OUT
    paths = {f.relative_to(folder).as_posix() for f in folder.rglob("*") if f.is_file()}
    if args.sync_main or args.check_main:
        main_export(folder, paths, args.sync_main)
        return
    git_dir = git("rev-parse", "--absolute-git-dir")
    with TemporaryDirectory() as temp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(temp) / "index"),
                   GIT_DIR=git_dir, GIT_WORK_TREE=str(folder))
        git("add", "--", *sorted(paths), cwd=folder, env=env)
        tree = git("write-tree", cwd=folder, env=env)
    if set(git("ls-tree", "--name-only", "-r", tree).splitlines()) != paths:
        raise RuntimeError("The Git tree differs from the tested export")
    print(f"Verified {len(paths)} files in Git tree {tree}", flush=True)
    if not args.push:
        return
    parents = []
    if git("ls-remote", "--heads", "origin", REF):
        git("fetch", "origin", REF)
        parent = git("rev-parse", "FETCH_HEAD")
        if git("rev-parse", parent + "^{tree}") == tree:
            print("The branch already contains this export.")
            return
        parents = ["-p", parent]
    commit = git("commit-tree", tree, *parents, "-m", "Publish the restored travel blog for GitHub Pages")
    git("push", "origin", f"{commit}:{REF}")
    remote = git("ls-remote", "--heads", "origin", REF).split()[0]
    if remote != commit:
        raise RuntimeError("Could not verify the published branch")
    print(f"Verified origin/gh-pages at {remote}")


if __name__ == "__main__":
    main()
