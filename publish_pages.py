"""Prepare a static-only gh-pages branch. Push only with an explicit --push."""
import argparse
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

import build

REF = "refs/heads/gh-pages"


def git(*args, cwd=build.ROOT, env=None):
    return subprocess.check_output(["git", *args], cwd=cwd, env=env, text=True).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--push", action="store_true", help="Publish to the gh-pages branch on origin")
    args = parser.parse_args()
    subprocess.run([sys.executable, "-E", "tests/check.py", "--pages"], cwd=build.ROOT, check=True)
    # The private source branch and normal staging area never enter the export.
    folder = build.PAGES_OUT
    paths = {f.relative_to(folder).as_posix() for f in folder.rglob("*") if f.is_file()}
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
