import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
VERSION = "2026-12-12.1"
START = f"<!-- pm-instructions: {VERSION} start -->"
END = f"<!-- pm-instructions: {VERSION} end -->"
ADAPTERS = {"claude": ".claude/CLAUDE.md", "cursor": ".cursorrules"}
LANDING_BYTES = 20379
LANDING_END = b"<!-- pm-landing: end -->\n"
PINS = {
    "starter": "d2864f271bd356ee68ef96157a876f528d537f80c9da548d8efb5f0cf515c098",
    "author": "cf050fbb3cb804a2902e8554e7983c7ce078509c059dbd6a3cc10c7a7624e107",
    "browser": "b3e1b964b15b2360e67baebe386cf8feaf22ba39db9765f444721fe97f282869",
    "ledger": "3cc681e8649dd22a79a851a61a779fce58839024352f36118b344b2cf1303234",
    "landing": "4b30485e1d1f57d54778dc09014430cd88b4e25c70707d871e746636fd1f15d4",
}
PAGE_BYTES = 4096


def visible(path, edge):
    return f"PM {VERSION} {path} {edge}"


def unavailable(relative, reason="Missing checkout file"):
    return ValueError(
        f"{reason} {relative}. Preserve local edits. Inspect `git status --short -- {relative}` and "
        f"`git show HEAD:{relative}`. For a sparse omission read `git show HEAD:AGENTS.md` and follow Sparse checkout. "
        "In a sparse checkout branch owners may use `git sparse-checkout add scripts .claude`. For a deletion use a clean full checkout "
        "of the same trusted commit and rerun `python3 -B scripts/pm-rules.py --check`.")


def lf(path):
    raw = path.read_bytes()
    body = raw.replace(b"\r\n", b"\n")
    if raw != body and raw != body.replace(b"\n", b"\r\n"):
        raise ValueError(f"Mixed line endings in {path}")
    return body


def recovery_root():
    marker = ROOT / "recovery-root"
    archive = ROOT / "rules.tar"
    if not marker.exists() and not archive.exists():
        return None
    if marker.is_symlink() or archive.is_symlink() or not marker.is_file() or not archive.is_file():
        raise ValueError("Incomplete sparse recovery. Restore the packet again.")
    text = marker.read_text(encoding="utf-8").removesuffix("\n")
    checkout = Path(text)
    if not checkout.is_absolute() or not checkout.is_dir() or checkout.resolve() == ROOT:
        raise ValueError("Sparse checkout unavailable. Restore the packet again.")
    return checkout.resolve()


def verify_omission(root, relative, archived):
    def git(*args, data=None):
        run = subprocess.run(["git", "--no-optional-locks", "-C", str(root), *args],
                             capture_output=True, input=data)
        if run.returncode:
            raise ValueError(f"Cannot verify sparse checkout state for {relative}")
        return run.stdout

    if git("config", "--bool", "--default", "false", "--get", "core.sparseCheckout").strip() != b"true":
        raise unavailable(relative)
    record = git("ls-files", "-t", "--stage", "-z", "--", relative)
    head = git("ls-tree", "-z", "HEAD", "--", relative)
    entry = head.partition(b"\t")[0].split()
    if (len(entry) != 3 or entry[0] not in (b"100644", b"100755") or entry[1] != b"blob"
            or record != b"S " + entry[0] + b" " + entry[2] + b" 0\t" + relative.encode() + b"\0"):
        raise unavailable(relative, "Deleted, staged or untracked checkout file")
    if git("cat-file", "blob", entry[2].decode()).replace(b"\r\n", b"\n") != archived:
        raise ValueError(f"Archived copy no longer matches HEAD for {relative}")
    help_text = subprocess.run(["git", "--no-optional-locks", "-C", str(root),
                                "sparse-checkout", "-h"], capture_output=True)
    if b"check-rules" in help_text.stdout + help_text.stderr:
        if git("sparse-checkout", "check-rules", "-z", data=relative.encode() + b"\0"):
            raise unavailable(relative, "Expected in-cone checkout file")


def read_lf(path):
    relative = path.relative_to(ROOT)
    try:
        body = lf(path)
    except (FileNotFoundError, NotADirectoryError) as error:
        raise unavailable(relative.as_posix()) from error
    root = recovery_root()
    if root is not None:
        live = root / relative
        if not live.exists():
            verify_omission(root, relative.as_posix(), body)
        if live.resolve() != live or live.is_symlink() or (live.exists() and lf(live) != body):
            raise ValueError(f"Applicable checkout file differs from recovery copy at {live}")
    return body


def source(name):
    path = ROOT / ("AGENTS.md" if name == "starter" else f"scripts/pm-rules/{name}.md")
    body = read_lf(path)
    if name == "landing":
        if body[LANDING_BYTES:] != LANDING_END:
            raise ValueError(f"Expected the exact landing end marker after {LANDING_BYTES} LF bytes")
        body = body[:LANDING_BYTES]
    if sha256(body).hexdigest() != PINS[name]:
        raise ValueError(f"SHA-256 mismatch for {path} in release {VERSION}")
    return body


def adapter(starter, target):
    text = starter.decode()
    setup = text[text.index("## Limits\n"):text.index("## Before acting\n")]
    reading = text[text.index("Run `python3 -B scripts/pm-rules.py <guide>`"):text.index("**Without an active adapter**")]
    routes = text[text.index("## Task routes\n"):text.index(visible("AGENTS.md", "END"))]
    if target == ADAPTERS["cursor"]:
        name = "cursor"
        gate = "In Cursor run `python3 scripts/pm-plans-verify.py run-gates` after governance or plan-support changes."
        routes = routes[:routes.index("On the shared route,")]
    else:
        name = "claude"
        gate = ("For standalone checks in Claude run `python3 scripts/pm-plans-verify.py run-gates` "
                "only when the prompt requests maintenance or verification.")
    return f"""\
{START}
{visible(target, "START")}

# Puppet Master

Check visible START and END lines for this path and edition. If a line or passage is missing, pause and read `{target}` in full from the trusted root. Start with `Plans/00-plans-index.md` navigation for canon decisions. Skip Plans reading for status and unrelated tasks.

{setup}## Before acting

Use the complete root `AGENTS.md` once. If its text and both visible lines for this edition are already present, skip the second read. Otherwise read every page of the verified starter with `python3 -B scripts/pm-rules.py starter --adapter {name}` before acting. Append `--adapter {name}` to every guide call.

{reading}{gate} Keep aggregate checks outside per-plan seals.

{routes}{visible(target, "END")}
{END}
""".encode()


def verify_adapters(starter, names):
    for name in names:
        target = ADAPTERS[name]
        if read_lf(ROOT / target) != adapter(starter, target):
            raise ValueError(f"{target} differs from its generated instructions for {VERSION}")


def pages(body):
    while len(body) > PAGE_BYTES:
        for separator in (b"\n\n", b"\n", b". ", b" "):
            boundary = body.rfind(separator, PAGE_BYTES // 2, PAGE_BYTES)
            if boundary >= 0:
                cut = boundary + len(separator)
                break
        else:
            cut = PAGE_BYTES
            while body[cut] & 192 == 128:
                cut -= 1
        yield body[:cut]
        body = body[cut:]
    yield body


def render(name, body, page):
    parts = list(pages(body))
    count = len(parts)
    if page is not None and not 1 <= page <= count:
        raise ValueError(f"Choose a page from 1 to {count} for {name}")
    size = len(body)
    selection = "All pages" if page is None else f"Only page {page}"
    header = f"PM {VERSION} {name} | {selection} of {count} | {size} LF bytes | SHA-256 {PINS[name]}\n"
    output = [header.encode()]
    for number, part in enumerate(parts, 1):
        if page is None or number == page:
            label = f"PM {VERSION} {name} {number}/{count}"
            output.extend((f"START {label} | {len(part)} bytes | SHA-256 {sha256(part).hexdigest()}\n".encode(),
                           part, f"\nEND {label}\n".encode()))
    return b"".join(output)


def run():
    parser = argparse.ArgumentParser(
        allow_abbrev=False,
        description="Read a verified Puppet Master guide. Check each numbered start and end marker.",
        epilog="For approved changes update the version, markers and LF pins, regenerate both adapters "
               "from --emit-adapter output, then run --check from the full checkout.")
    parser.add_argument("guide", choices=PINS, nargs="?")
    parser.add_argument("--page", type=int, help="Recover a single page of the selected guide")
    parser.add_argument("--adapter", choices=ADAPTERS, action="append", default=[],
                        help="Verify each active adapter on guide reads. Landing always checks all sources and adapters.")
    parser.add_argument("--check", action="store_true", help="Check all sources and adapters without displaying them")
    parser.add_argument("--emit-adapter", choices=ADAPTERS.values(), help="Print a generated adapter without writing files")
    args = parser.parse_args()
    if sum((args.guide is not None, args.check, args.emit_adapter is not None)) != 1:
        parser.error("Choose one guide, --check or --emit-adapter")
    if (args.page is not None or args.adapter) and not args.guide:
        parser.error("--page and --adapter require a guide")
    if recovery_root() is not None:
        read_lf(ROOT / "scripts/pm-rules.py")
    starter = source("starter")
    opening = (START + "\n" + visible("AGENTS.md", "START") + "\n").encode()
    closing = (visible("AGENTS.md", "END") + "\n" + END + "\n").encode()
    if not starter.startswith(opening) or not starter.endswith(closing):
        raise ValueError("The starter has the wrong machine or visible release markers")
    full = args.check or args.emit_adapter or args.guide == "landing"
    guides = {"starter": starter}
    for name in PINS:
        if name != "starter" and (full or name == args.guide):
            guides[name] = source(name)
    if args.emit_adapter:
        return adapter(starter, args.emit_adapter)
    verify_adapters(starter, ADAPTERS if full else args.adapter)
    if args.check:
        return f"PM {VERSION} sources and adapters match. No guides displayed.\n".encode()
    return render(args.guide, guides[args.guide], args.page)


if __name__ == "__main__":
    try:
        sys.stdout.buffer.write(run())
    except (OSError, ValueError) as error:
        sys.exit(f"Stop the affected action. {error}")
