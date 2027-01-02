"""Decides if a pull request to `workshop` may merge by itself: it only adds or changes work in one
folder of work-in-progress/.

It reads the commit with git and never checks it out or runs anything from it. What it can't see
(held-out items, somebody else's text) is the author's to check before they open the pull request.
"""

import os
import re
import subprocess
import sys

from work_in_progress import has_key

# A request for an automatic run (stationhouse-requests/README.md). Stationhouse reads it from the open pull request, and answers there.
RUN_REQUEST = re.compile(r"stationhouse-requests/[^/]+/request\.yaml")
FOLDER = re.compile(r"work-in-progress/([a-z0-9][a-z0-9-]{1,59})/(.+)")
MAX_FILES, MAX_FILE, MAX_TOTAL = 100, 1_000_000, 5_000_000
# Coding agents read these as instructions, wherever they are.
AGENT_FILES = {"agents.md", "agents.override.md", "agent.md", "claude.md", "claude.local.md", "gemini.md", "skill.md"}


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True).stdout


def merged(base, head):
    """The tree that merging `head` into `base` gives, or None if they conflict or share no history."""
    if subprocess.run(["git", "merge-base", base, head], capture_output=True).returncode == 1:
        return None
    result = subprocess.run(["git", "merge-tree", "--write-tree", "--no-messages", base, head], capture_output=True)
    if result.returncode == 1:
        return None
    result.check_returncode()
    return result.stdout.decode().strip()


def is_run_request(base, head):
    """If the pull request asks for an automatic run: it's right as it is, it never merges, and it needs no comment from here."""
    tree = merged(base, head)
    paths = git("diff", "--name-only", "--no-renames", "-z", base, tree).decode("utf-8", "replace").split("\0") if tree else []
    return any(RUN_REQUEST.fullmatch(path) for path in paths)


def problems(base, head):
    """Why `head` can't merge into `base` by itself, as sentences; empty if it can. No text from the pull request is in them."""
    # What `base` would get, not what `head` changed since they split: with an unusual history the two can differ.
    tree = merged(base, head)
    if tree is None:
        return ["It conflicts with newer work on `workshop`, or doesn't start from it. Bring your branch up to date with `workshop`, and keep other people's changes."]
    fields = git("diff", "--raw", "--no-renames", "--no-abbrev", "-z", base, tree).decode("utf-8", "replace").split("\0")[:-1]
    changes = [(*fields[i].lstrip(":").split(), fields[i + 1]) for i in range(0, len(fields), 2)]
    if not changes:
        return ["It changes nothing."]
    if len(changes) > MAX_FILES:
        return [f"It changes more than {MAX_FILES} files."]
    found, folders, total = set(), set(), 0
    for _, mode, _, blob, status, path in changes:
        inside = FOLDER.fullmatch(path)
        if not inside:
            found.add("It changes something outside a folder of its own, like `work-in-progress/my-evaluation/`. The folder's name has small letters, digits and hyphens.")
            continue
        folders.add(inside[1])
        parts = inside[2].lower().split("/")
        if status == "D":
            found.add("It deletes or renames a file.")
            continue
        if mode not in ("100644", "100755"):
            found.add("It has a symbolic link or a submodule.")
            continue
        if any(part.startswith(".") for part in parts):
            found.add("It has a hidden file or folder (its name starts with a dot).")
        if parts[-1] in AGENT_FILES:
            found.add("It has a file that coding agents read as instructions, for example `AGENTS.md`.")
        if parts[-1] in ("request.yaml", "request.yml"):
            found.add("It has a `request.yaml`: that's a request for compute, which goes another way.")
        if parts[-1].endswith(".eval"):
            found.add("It has an Inspect log (`.eval`). Logs hold evaluation items.")
        size = int(git("cat-file", "-s", blob))
        total += size
        if size > MAX_FILE:
            found.add("It has a file over 1 MB. Put large data on Hugging Face and link it.")
        elif has_key(path) or has_key(git("cat-file", "blob", blob).decode("utf-8", "replace")):
            found.add("Something in it looks like a key or a password. If it's a real one, replace it now: it's public already.")
    if len(folders) > 1:
        found.add("It changes more than one folder.")
    if total > MAX_TOTAL:
        found.add("It has more than 5 MB in all.")
    return sorted(found)


if __name__ == "__main__":
    if is_run_request(sys.argv[1], sys.argv[2]):
        # Neither true nor false: the workflow doesn't merge it, and says nothing.
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write("merge=never\n")
        print("It's a request for an automatic run.")
        sys.exit()
    why = problems(sys.argv[1], sys.argv[2])
    with open(os.environ["GITHUB_OUTPUT"], "a") as out:
        out.write(f"merge={'false' if why else 'true'}\n")
    with open(sys.argv[3], "w") as note:
        note.write(
            "This doesn't merge by itself:\n\n"
            + "".join(f"- {reason}\n" for reason in why)
            + "\nPush a fix to the same branch and it's checked again. If it's right as it is, a person from Stationhouse can merge it.\n"
        )
    print("\n".join(why) or "It can merge.")
