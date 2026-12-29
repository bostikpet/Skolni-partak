"""Read-only integrity and accidental-overwrite guard for project rules."""
import hashlib
import pathlib
import subprocess
import sys

LOCK = ".github/project-rules.sha256"
PATHS = [
  ".github/scripts/distribute.sh",
  ".github/workflows/apk-release.yml",
  ".github/workflows/skolni-content-builder-v1.yml",
  ".github/workflows/pdf-probe.yml",
  "AGENTS.md",
  "docs/CONTENT_STANDARD.md",
  "docs/PROJECT.md",
  "docs/DECISIONS.md",
  "docs/PROJECT_RULES_PROTECTION.md",
  ".github/CODEOWNERS",
  ".github/scripts/check_project_rules.py",
  ".github/workflows/project-rules-guard.yml",
  ".github/workflows/book-upgrades.yml",
  "media/publication.py",
  "media/release_guard.py",
  "media/test_publication.py",
  "media/test_release_guard.py"
]
PROTECTED = set(PATHS) | {LOCK}


def git(*args):
    return subprocess.check_output(["git", *args], stderr=subprocess.DEVNULL)


def blob(ref, path):
    entry = git("ls-tree", "-z", ref, "--", path)
    # Reject deletions, symlinks and submodules, not just changed bytes.
    if not entry or entry.split(b" ", 1)[0] not in (b"100644", b"100755"):
        raise ValueError(f"{ref}: missing or unsafe protected file {path}")
    return git("show", f"{ref}:{path}")


def instructions(ref):
    paths = git("ls-tree", "-r", "--name-only", "-z", ref).decode().split("\0")
    return {p for p in paths if pathlib.PurePosixPath(p).name.lower() in
            {"agents.md", "agents.override.md"}}


def check(ref):
    lines = blob(ref, LOCK).decode("utf-8").splitlines()
    expected = {}
    for line in lines:
        digest, path = line.split("  ", 1)
        if path in expected or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("Invalid lock manifest")
        expected[path] = digest
    if set(expected) != set(PATHS):
        raise ValueError("Protected file list does not match lock manifest")
    for path in PATHS:
        if hashlib.sha256(blob(ref, path)).hexdigest() != expected[path]:
            raise ValueError(f"SHA-256 mismatch: {path}")
    if instructions(ref) != {"AGENTS.md"}:
        raise ValueError("Unexpected alternative AGENTS instructions")
    print(f"PASS: {len(PATHS)} protected file hashes at {ref}")


def compare(base, candidate):
    check(base)
    check(candidate)
    # Compare exact tree entries (also file modes) to trusted base, not only
    # a manifest supplied by the proposed change.
    changed = set(git("diff", "--name-only", "-z", "--no-renames", base, candidate).decode().split("\0"))
    # Existing controls must match the trusted base even when a candidate
    # supplies a replacement lock. Cover new workflow names as well.
    bad = sorted(p for p in changed if p in PROTECTED or p in
                 {"fers/check.py", "fers/test.py", "docs/FERS.md"} or
                 p.startswith((".github/workflows/", ".github/scripts/", ".github/legacy/")))
    if bad:
        raise ValueError("Unapproved protected change(s): " + ", ".join(bad))
    print("PASS: approved rules unchanged from base")


if __name__ == "__main__":
    try:
        if len(sys.argv) == 3 and sys.argv[1] == "check":
            check(sys.argv[2])
        elif len(sys.argv) == 4 and sys.argv[1] == "compare":
            compare(sys.argv[2], sys.argv[3])
        else:
            raise ValueError("Usage: check REF | compare BASE CANDIDATE")
    except (ValueError, UnicodeError, subprocess.CalledProcessError) as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        sys.exit(1)
