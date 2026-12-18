#!/usr/bin/env python3
"""Export and restore an existing qualified AROS hosted SDK pair. Never builds AROS."""
import argparse
import ctypes
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path, PurePosixPath

REPO = "JJDSNT/aros-sdk"
SCHEMA = 1
TARGET = "hosted-x86_64"
PARTS = ("toolchain", "guest", "metadata")
ROOTS = {"crosstools": "toolchain", "guest": "guest", "bin": "metadata",
         "qualification": "metadata", "README.md": "metadata", "pair.json": "metadata"}
HEX = re.compile(r"[0-9a-f]{64}")
REV = re.compile(r"[0-9a-f]{40}")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")


class Error(Exception):
    pass


def require(condition, message):
    if not condition:
        raise Error(message)


def sha_file(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def path_parts(path):
    require(isinstance(path, str) and path and "\x00" not in path and
            "\\" not in path and all(ord(x) >= 32 for x in path),
            f"invalid path: {path!r}")
    parts = path.split("/")
    require(all(p not in ("", ".", "..") for p in parts), f"unsafe path: {path}")
    return parts


def part_for(path):
    parts = path_parts(path)
    require(parts[0] in ROOTS, f"unexpected payload path: {path}")
    return ROOTS[parts[0]]


def host_info():
    libc = os.confstr("CS_GNU_LIBC_VERSION")
    require(platform.system() == "Linux" and platform.machine() == "x86_64" and
            libc and libc.startswith("glibc "), "expected a Linux x86_64 glibc host")
    return {"system": "Linux", "machine": "x86_64", "glibc_observed": libc.split()[1]}


def glibc_tuple(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", value),
            "invalid glibc version")
    return tuple(int(x) for x in value.split("."))


def checked_host(manifest):
    h = host_info()
    require(h["system"] == manifest["host"]["system"] and
            h["machine"] == manifest["host"]["machine"] and
            glibc_tuple(h["glibc_observed"]) >= glibc_tuple(manifest["host"]["glibc_observed"]),
            "host does not meet conservative packaging-host baseline")


def pair_prefix(prefix, pair):
    require(isinstance(prefix, str) and prefix.startswith("/") and
            "//" not in prefix, "invalid absolute pair prefix")
    path_parts(prefix[1:])
    p = PurePosixPath(prefix)
    require(p.name == pair and p.parent.name == TARGET and
            p.parent.parent.name == "aros-sdk", "prefix must end in aros-sdk/hosted-x86_64/<pair>")
    return p


def link_target(path, target, prefix):
    require(isinstance(target, str) and target and "\x00" not in target and
            "\\" not in target and all(ord(x) >= 32 for x in target),
            f"invalid symlink: {path}")
    if target.startswith("/"):
        # Preserve absolute symlinks only within the documented exact prefix.
        base = str(prefix) + "/"
        require(target.startswith(base), f"external symlink: {path} -> {target}")
        stack, remaining = [], target[len(base):].split("/")
    else:
        stack, remaining = path.split("/")[:-1], target.split("/")
    # Reject interior "..": lexically collapsing it after an unresolved
    # symlink could differ from POSIX path resolution. Leading relative ".."
    # is safe because all archive parent directories are real directories.
    non_parent = False
    for p in remaining:
        if p in ("", "."):
            continue
        if p == "..":
            require(not non_parent and not target.startswith("/"),
                    f"ambiguous symlink path: {path} -> {target}")
            require(stack, f"escaping symlink: {path} -> {target}")
            stack.pop()
        else:
            non_parent = True
            stack.append(p)
    require(stack, f"symlink points at pair root: {path}")
    result = "/".join(stack)
    part_for(result)
    return result


def resolve_entry(path, entries, prefix):
    # Resolve symlink components against the manifest, never against staging/host FS.
    pending = path_parts(path)
    resolved = []
    hops = 0
    while pending:
        resolved.append(pending.pop(0))
        key = "/".join(resolved)
        require(key in entries, f"missing/dangling payload path: {key}")
        e = entries[key]
        if e["type"] == "link":
            hops += 1
            require(hops <= 64, f"symlink cycle: {path}")
            pending = path_parts(link_target(key, e["target"], prefix)) + pending
            resolved = []
        elif pending:
            require(e["type"] == "dir", f"non-directory in link path: {key}")
    return entries["/".join(resolved)]


def read_json(path):
    return json.loads(path.read_bytes())


def valid_pair_json(data, entries, prefix):
    require(isinstance(data, dict) and isinstance(data.get("target"), str) and
            data["target"].split(" ")[0] == TARGET, "pair.json is not hosted-x86_64")
    require(REV.fullmatch(data.get("aros_revision", "")), "invalid AROS source revision")
    artifacts = data.get("artifacts")
    require(isinstance(artifacts, dict) and artifacts, "pair.json lacks artifact hashes")
    # Enforce the same essential toolchain/SDK/image contract as the recorded pair.
    for name in ("crosstools/x86_64-aros-gcc", "crosstools/x86_64-aros-g++",
                 "guest/Developer/lib/libpthread.a", "guest/boot/linux/kernel",
                 "guest/boot/linux/AROSBootstrap"):
        require(name in artifacts, f"required artifact not in pair.json: {name}")
    for path, digest in artifacts.items():
        require(isinstance(digest, str) and HEX.fullmatch(digest), f"invalid artifact hash: {path}")
        entry = resolve_entry(path, entries, prefix)
        require(entry["type"] == "file" and entry["sha256"] == digest,
                f"qualified artifact mismatch: {path}")
    require("qualification" in data and data["qualification"], "missing qualification record")


def scan_pair(root):
    result = {}

    def visit(path, rel):
        info = path.lstat()
        mode = stat.S_IMODE(info.st_mode)
        e = {"path": rel, "part": part_for(rel), "mode": mode}
        require(mode <= 0o777, f"special permission bits not permitted: {rel}")
        if stat.S_ISLNK(info.st_mode):
            e.update(type="link", target=os.readlink(path))
        elif stat.S_ISREG(info.st_mode):
            e.update(type="file", size=info.st_size, sha256=sha_file(path))
        elif stat.S_ISDIR(info.st_mode):
            e.update(type="dir")
        else:
            raise Error(f"unsupported special file: {rel}")
        result[rel] = e
        if e["type"] == "dir":
            for child in sorted(path.iterdir()):
                visit(child, rel + "/" + child.name)

    for name in ROOTS:
        visit(root / name, name)
    return result


def validate_entries(payload, prefix):
    require(isinstance(payload, list) and payload, "empty/invalid payload manifest")
    entries = {}
    for e in payload:
        require(isinstance(e, dict), "invalid payload entry")
        path = e.get("path")
        require(part_for(path) == e.get("part") and path not in entries,
                f"invalid/duplicate payload entry: {path}")
        require(type(e.get("mode")) is int and 0 <= e["mode"] <= 0o777,
                f"invalid mode: {path}")
        kind = e.get("type")
        require(kind in ("file", "dir", "link"), f"invalid file type: {path}")
        keys = {"path", "part", "mode", "type"}
        if kind == "file":
            require(type(e.get("size")) is int and e["size"] >= 0 and
                    isinstance(e.get("sha256"), str) and HEX.fullmatch(e["sha256"]),
                    f"invalid file metadata: {path}")
            keys |= {"size", "sha256"}
        elif kind == "link":
            link_target(path, e.get("target"), prefix)
            keys.add("target")
        require(set(e) == keys, f"unexpected payload fields: {path}")
        entries[path] = e
    for path, e in entries.items():
        parent = str(PurePosixPath(path).parent)
        if parent != ".":
            require(parent in entries and entries[parent]["type"] == "dir",
                    f"missing directory or symlink parent: {path}")
        if e["type"] == "link":
            resolve_entry(path, entries, prefix)
    for root in ROOTS:
        require(root in entries and entries[root]["type"] ==
                ("file" if root in ("README.md", "pair.json") else "dir"),
                f"required root missing or wrong type: {root}")
    for name in ("guest/Developer", "guest/boot/linux", "bin/x86_64-aros-gcc",
                 "bin/x86_64-aros-g++"):
        require(name in entries, f"missing SDK contract: {name}")
    for name in ("bin/x86_64-aros-gcc", "bin/x86_64-aros-g++"):
        e = resolve_entry(name, entries, prefix)
        require(e["type"] == "file" and e["mode"] & 0o111, f"non-executable compiler: {name}")
    return entries


def validate_manifest(m):
    require(isinstance(m, dict) and m.get("schema") == SCHEMA and
            m.get("target") == TARGET, "unsupported SDK manifest")
    pair = m.get("pair")
    require(isinstance(pair, str) and NAME.fullmatch(pair), "invalid pair name")
    prefix = pair_prefix(m.get("required_prefix"), pair)
    require(isinstance(m.get("metadata_revision"), str) and REV.fullmatch(m["metadata_revision"]),
            "invalid metadata commit")
    require(isinstance(m.get("aros_revision"), str) and REV.fullmatch(m["aros_revision"]),
            "invalid source commit")
    require(type(m.get("package_revision")) is int and m["package_revision"] >= 1,
            "invalid packaging revision")
    require(m.get("release_tag") == f"sdk-{TARGET}-{pair}-r{m['package_revision']}",
            "release tag must match identity")
    host = m.get("host")
    require(isinstance(host, dict) and host.get("system") == "Linux" and
            host.get("machine") == "x86_64", "invalid packaging host")
    glibc_tuple(host.get("glibc_observed"))
    entries = validate_entries(m.get("payload"), prefix)
    assets = m.get("assets")
    require(isinstance(assets, dict) and set(assets) == set(PARTS), "missing archive part")
    for part, a in assets.items():
        require(isinstance(a, dict) and set(a) == {"name", "size", "sha256"} and
                a["name"] == f"{pair}-{part}.tar.xz" and type(a["size"]) is int and
                a["size"] > 0 and isinstance(a["sha256"], str) and HEX.fullmatch(a["sha256"]),
                f"invalid archive descriptor: {part}")
    return entries, prefix


def checksums(m, digest):
    return (f"{digest}  manifest.json\n" +
            "".join(f"{a['sha256']}  {a['name']}\n" for a in
                    sorted(m["assets"].values(), key=lambda x: x["name"]))).encode()


def create_archive(root, entries, part, dest):
    with tarfile.open(dest, "w:xz", format=tarfile.PAX_FORMAT, preset=3) as tar:
        for path, e in sorted(entries.items()):
            if e["part"] != part:
                continue
            info = tarfile.TarInfo(path)
            info.mode = e["mode"]
            info.mtime = 0
            if e["type"] == "dir":
                info.type = tarfile.DIRTYPE
                tar.addfile(info)
            elif e["type"] == "link":
                info.type = tarfile.SYMTYPE
                info.linkname = e["target"]
                tar.addfile(info)
            else:
                info.size = e["size"]
                with open(root / path, "rb") as src:
                    tar.addfile(info, src)


def regular(path):
    require(path.is_file() and not path.is_symlink(), f"missing/non-regular bundle file: {path}")


def load_bundle(bundle, pin):
    require(isinstance(pin, str) and HEX.fullmatch(pin), "pin a SHA-256 manifest digest")
    regular(bundle / "manifest.json")
    raw = (bundle / "manifest.json").read_bytes()
    require(sha_bytes(raw) == pin, "manifest SHA-256 mismatch")
    m = json.loads(raw)
    entries, prefix = validate_manifest(m)
    regular(bundle / "SHA256SUMS")
    require((bundle / "SHA256SUMS").read_bytes() == checksums(m, pin),
            "SHA256SUMS does not match pinned manifest")
    for a in m["assets"].values():
        p = bundle / a["name"]
        regular(p)
        require(p.stat().st_size == a["size"] and sha_file(p) == a["sha256"],
                f"archive checksum/size mismatch: {p.name}")
    return m, entries, prefix


def archive_contents(bundle, m, entries, prefix, stage=None):
    seen = set()
    pair_data = None
    # Verify manifest paths before unpacking anything; create only expected real dirs.
    if stage is not None:
        for path, e in sorted(entries.items()):
            if e["type"] == "dir":
                (stage / path).mkdir(mode=0o700)
    for part in PARTS:
        with tarfile.open(bundle / m["assets"][part]["name"], "r|xz") as tar:
            for item in tar:
                path = item.name
                require(path in entries and path not in seen, f"unknown/duplicate archive member: {path}")
                e = entries[path]
                require(e["part"] == part and item.mode == e["mode"],
                        f"archive member part/mode mismatch: {path}")
                seen.add(path)
                if e["type"] == "dir":
                    require(item.isdir() and item.size == 0, f"expected directory: {path}")
                elif e["type"] == "link":
                    require(item.issym() and item.size == 0 and item.linkname == e["target"],
                            f"symlink mismatch: {path}")
                    # Create links only after all regular files have been verified/written.
                else:
                    require(item.isreg() and item.size == e["size"], f"expected regular file: {path}")
                    data = tar.extractfile(item)
                    require(data is not None, f"cannot read file: {path}")
                    h = hashlib.sha256()
                    out = open(stage / path, "xb") if stage is not None else None
                    chunks = [] if path == "pair.json" else None
                    if chunks is not None:
                        require(e["size"] <= 1024 * 1024, "pair.json too large")
                    try:
                        with data:
                            for block in iter(lambda: data.read(1024 * 1024), b""):
                                h.update(block)
                                if out:
                                    out.write(block)
                                if chunks is not None:
                                    chunks.append(block)
                    finally:
                        if out:
                            out.close()
                    require(h.hexdigest() == e["sha256"], f"payload checksum mismatch: {path}")
                    if stage is not None:
                        (stage / path).chmod(e["mode"])
                    if chunks is not None:
                        pair_data = json.loads(b"".join(chunks))
    require(seen == set(entries), "archives do not cover the complete payload")
    valid_pair_json(pair_data, entries, prefix)
    require(pair_data["aros_revision"] == m["aros_revision"], "source revision mismatch")
    if stage is not None:
        for path, e in entries.items():
            if e["type"] == "link":
                (stage / path).symlink_to(e["target"])
        for path, e in sorted(entries.items(), reverse=True):
            if e["type"] == "dir":
                (stage / path).chmod(e["mode"])


def no_replace(source, dest):
    # Linux renameat2 ensures even a concurrent empty destination cannot be overwritten.
    libc = ctypes.CDLL(None, use_errno=True)
    require(hasattr(libc, "renameat2"), "renameat2 unavailable; refusing unsafe install")
    fn = libc.renameat2
    fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    fn.restype = ctypes.c_int
    if fn(-100, os.fsencode(source), -100, os.fsencode(dest), 1) != 0:
        errno = ctypes.get_errno()
        raise OSError(errno, os.strerror(errno), str(dest))


def prepare_destination(path):
    require(path.is_absolute() and path.parent.resolve(strict=True) == path.parent,
            f"destination must have an existing canonical parent: {path}")
    require(not os.path.lexists(path), f"destination already exists: {path}")


def check_space(parent, entries):
    required = sum(e.get("size", 0) for e in entries.values())
    require(shutil.disk_usage(parent).free >= required + 16 * 1024 * 1024,
            "not enough free space for payload and staging")


def pack(args):
    root = args.pair.resolve(strict=True)
    pair = root.name
    prefix = pair_prefix(str(root), pair)
    require(NAME.fullmatch(pair), "invalid pair name")
    out = args.output.absolute()
    require(root not in out.parents and root != out, "output must be outside the reference pair")
    prepare_destination(out)
    entries = scan_pair(root)
    validate_entries(list(entries.values()), prefix)
    data = read_json(root / "pair.json")
    valid_pair_json(data, entries, prefix)
    revision = args.metadata_revision or subprocess.check_output(
        ["git", "-C", str(root), "rev-parse", "HEAD"], text=True).strip()
    require(REV.fullmatch(revision), "metadata revision must be a full git commit SHA")
    require(args.package_revision >= 1, "package revision must be positive")
    check_space(out.parent, entries)
    m = {"schema": SCHEMA, "target": TARGET, "pair": pair,
         "required_prefix": str(prefix), "aros_revision": data["aros_revision"],
         "metadata_revision": revision, "package_revision": args.package_revision,
         "release_tag": f"sdk-{TARGET}-{pair}-r{args.package_revision}",
         "host": host_info(), "payload": list(entries.values()), "assets": {}}
    with tempfile.TemporaryDirectory(prefix=".sdk-pack-", dir=out.parent) as temp:
        stage = Path(temp) / "bundle"
        stage.mkdir()
        for part in PARTS:
            name = f"{pair}-{part}.tar.xz"
            p = stage / name
            create_archive(root, entries, part, p)
            m["assets"][part] = {"name": name, "size": p.stat().st_size, "sha256": sha_file(p)}
        raw = json_bytes(m)
        pin = sha_bytes(raw)
        (stage / "manifest.json").write_bytes(raw)
        (stage / "SHA256SUMS").write_bytes(checksums(m, pin))
        archive_contents(stage, *load_bundle(stage, pin))
        no_replace(stage, out)
    print(f"bundle: {out}\nrelease: {m['release_tag']}\nmanifest SHA-256: {pin}")
    print("Staged only. Review redistribution and private data before any upload.")


def verify(args):
    m, entries, prefix = load_bundle(args.bundle, args.manifest_sha256)
    archive_contents(args.bundle, m, entries, prefix)
    if args.installed:
        require(args.installed.resolve(strict=True) == Path(prefix), "wrong installed prefix")
        actual = scan_pair(args.installed)
        require(actual == entries, "installed payload differs from verified manifest")
    print(f"Integrity verified: {m['release_tag']}; not native runtime qualification.")


def gh(*args):
    subprocess.run(["gh", *args], check=True)


def download(release, directory, pin):
    require(NAME.fullmatch(release), "invalid release tag")
    gh("release", "download", release, "--repo", REPO, "--dir", str(directory),
       "--pattern", "manifest.json", "--pattern", "SHA256SUMS")
    regular(directory / "manifest.json")
    raw = (directory / "manifest.json").read_bytes()
    require(sha_bytes(raw) == pin, "downloaded manifest SHA-256 mismatch")
    m = json.loads(raw)
    validate_manifest(m)
    require(m["release_tag"] == release, "release tag does not match manifest")
    gh("release", "download", release, "--repo", REPO, "--dir", str(directory),
       *(x for a in m["assets"].values() for x in ("--pattern", a["name"])))


def restore_local(bundle, args):
    m, entries, prefix = load_bundle(bundle, args.manifest_sha256)
    checked_host(m)
    dest = args.destination.absolute()
    require(dest == Path(prefix), f"SDK requires exact prefix: {prefix}")
    prepare_destination(dest)
    check_space(dest.parent, entries)
    with tempfile.TemporaryDirectory(prefix=".sdk-restore-", dir=dest.parent) as temp:
        stage = Path(temp) / "pair"
        stage.mkdir(mode=0o700)
        archive_contents(bundle, m, entries, prefix, stage)
        # No archive members were extracted by tarfile. All were type/path/hash checked.
        no_replace(stage, dest)
    print(f"Restored {m['release_tag']} to {dest}; current unchanged.")
    print("Reference payload is immutable by policy; boot an independent writable guest.")
    print("Native compile/link/boot checks still required.")


def restore(args):
    if args.bundle is not None:
        restore_local(args.bundle, args)
    else:
        require(args.download_dir is not None and args.download_dir.is_dir(),
                "--download-dir must name an existing workspace for binary downloads")
        require(HEX.fullmatch(args.manifest_sha256), "invalid manifest pin")
        with tempfile.TemporaryDirectory(prefix=".sdk-download-", dir=args.download_dir) as temp:
            bundle = Path(temp)
            download(args.release, bundle, args.manifest_sha256)
            restore_local(bundle, args)


def publish(args):
    m, entries, prefix = load_bundle(args.bundle, args.manifest_sha256)
    archive_contents(args.bundle, m, entries, prefix)
    files = [args.bundle / "manifest.json", args.bundle / "SHA256SUMS"] + [
        args.bundle / a["name"] for a in m["assets"].values()]
    print(f"Draft release: {REPO} / {m['release_tag']}")
    print(f"Metadata revision: {m['metadata_revision']}\nManifest SHA-256: {args.manifest_sha256}")
    for p in files:
        print(f"  {p.name}: {p.stat().st_size} bytes")
    if not args.upload_draft:
        print("Dry run. No network write. Use --upload-draft --reviewed-redistribution after review.")
        return
    require(args.reviewed_redistribution,
            "explicit redistribution/private-data review is required before upload")
    # No --clobber: create refuses an existing release. Use a new revision, not overwrite.
    gh("release", "create", m["release_tag"], "--repo", REPO, "--draft",
       "--target", m["metadata_revision"], "--title", m["release_tag"],
       "--notes", f"Candidate export of {m['pair']}. Inspect and remotely qualify before publishing. "
                  f"Manifest SHA-256: {args.manifest_sha256}",
       *(str(path.absolute()) for path in files))
    print("Draft staged. Publish only after remote qualification and explicit approval.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pack")
    p.add_argument("--pair", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--metadata-revision")
    p.add_argument("--package-revision", type=int, default=1)
    p.set_defaults(run=pack)
    p = sub.add_parser("verify")
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--manifest-sha256", required=True)
    p.add_argument("--installed", type=Path)
    p.set_defaults(run=verify)
    p = sub.add_parser("restore")
    source = p.add_mutually_exclusive_group(required=True)
    source.add_argument("--bundle", type=Path)
    source.add_argument("--release")
    p.add_argument("--download-dir", type=Path)
    p.add_argument("--manifest-sha256", required=True)
    p.add_argument("--destination", type=Path, required=True)
    p.set_defaults(run=restore)
    p = sub.add_parser("publish")
    p.add_argument("--bundle", type=Path, required=True)
    p.add_argument("--manifest-sha256", required=True)
    p.add_argument("--upload-draft", action="store_true")
    p.add_argument("--reviewed-redistribution", action="store_true")
    p.set_defaults(run=publish)
    args = parser.parse_args()
    try:
        args.run(args)
    except (Error, OSError, ValueError, KeyError, TypeError, tarfile.TarError,
            subprocess.CalledProcessError) as err:
        print(f"sdk-distribution: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
