#!/usr/bin/env python3
"""Disposable fixture tests; these are not native AROS qualification."""
import hashlib
import json
import os
import shutil
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
PAIR = "2026-12-12-37ec9a91d0-image"
REV = "a" * 40
SRC = "b" * 40


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class DistributionTests(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory(prefix="sdk-fixture-", dir=Path.cwd())
        self.addCleanup(self.workspace.cleanup)
        self.top = Path(self.workspace.name)
        self.pair = self.top / "aros-sdk/hosted-x86_64" / PAIR
        self.pair.mkdir(parents=True)
        self.bundle = self.top / "bundle"
        artifacts = {}
        for name in ("crosstools/x86_64-aros-gcc", "crosstools/x86_64-aros-g++",
                     "guest/Developer/lib/libpthread.a", "guest/boot/linux/kernel",
                     "guest/boot/linux/AROSBootstrap"):
            p = self.pair / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(("fixture data " + name).encode())
            p.chmod(0o755)
            artifacts[name] = sha(p)
        (self.pair / "bin").mkdir()
        (self.pair / "bin/x86_64-aros-gcc").symlink_to("../crosstools/x86_64-aros-gcc")
        (self.pair / "bin/x86_64-aros-g++").symlink_to(str(self.pair / "crosstools/x86_64-aros-g++"))
        (self.pair / "qualification").mkdir()
        (self.pair / "qualification/result.txt").write_text("fixture - not native qualification\n")
        (self.pair / "README.md").write_text("fixture - not a real SDK\n")
        (self.pair / "pair.json").write_text(json.dumps(
            {"target": "hosted-x86_64 (configure --target=linux-x86_64)", "aros_revision": SRC,
             "artifacts": artifacts, "qualification": {"test": "qualification/result.txt"}}))
        (self.pair / "guest/sentinel").write_bytes(b"unchanged")

    def run_cli(self, command, *args, ok=True, env=None):
        p = subprocess.run([str(TOOLS / (command + "-sdk.sh")), *map(str, args)],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env)
        self.assertEqual(p.returncode == 0, ok, p.stdout + p.stderr)
        return p.stdout + p.stderr

    def pack(self):
        self.run_cli("pack", "--pair", self.pair, "--output", self.bundle,
                     "--metadata-revision", REV)
        self.pin = sha(self.bundle / "manifest.json")
        return self.pin

    def verify(self, *extra, ok=True):
        return self.run_cli("verify", "--bundle", self.bundle,
                            "--manifest-sha256", self.pin, *extra, ok=ok)

    def restore(self, destination=None, ok=True):
        return self.run_cli("restore", "--bundle", self.bundle, "--manifest-sha256",
                            self.pin, "--destination", destination or self.pair, ok=ok)

    def move_original(self):
        self.backup = self.pair.parent / "original-preserved"
        self.pair.rename(self.backup)

    def rewrite_manifest(self, change):
        path = self.bundle / "manifest.json"
        data = json.loads(path.read_text())
        change(data)
        path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
        self.pin = sha(path)
        sums = self.pin + "  manifest.json\n"
        for a in sorted(data["assets"].values(), key=lambda x: x["name"]):
            sums += a["sha256"] + "  " + a["name"] + "\n"
        (self.bundle / "SHA256SUMS").write_text(sums)

    def test_export_restore_and_verify(self):
        original = sha(self.pair / "guest/sentinel")
        self.pack()
        self.verify("--installed", self.pair)
        self.assertEqual(sha(self.pair / "guest/sentinel"), original)
        self.move_original()
        self.restore()
        self.verify("--installed", self.pair)
        self.assertEqual(sha(self.pair / "guest/sentinel"), original)
        self.assertTrue(os.access(self.pair / "bin/x86_64-aros-gcc", os.X_OK))
        self.assertEqual(os.readlink(self.pair / "bin/x86_64-aros-g++"),
                         str(self.pair / "crosstools/x86_64-aros-g++"))
        self.assertFalse((self.pair.parent / "current").exists())

    def test_refuse_overwrite(self):
        self.pack()
        self.restore(ok=False)
        self.verify("--installed", self.pair)

    def test_refuse_relocation(self):
        self.pack()
        self.restore(self.pair.parent / "other", ok=False)
        self.assertFalse((self.pair.parent / "other").exists())

    def test_corrupt_archive(self):
        self.pack()
        p = self.bundle / (PAIR + "-guest.tar.xz")
        with p.open("ab") as f:
            f.write(b"corruption")
        self.verify(ok=False)
        self.move_original()
        self.restore(ok=False)
        self.assertFalse(self.pair.exists())

    def test_wrong_manifest_pin(self):
        self.pack()
        self.pin = "0" * 64
        self.verify(ok=False)

    def test_symlink_outside_pair_rejected(self):
        (self.pair / "guest/escape").symlink_to("/etc/passwd")
        self.run_cli("pack", "--pair", self.pair, "--output", self.bundle,
                     "--metadata-revision", REV, ok=False)
        self.assertFalse(self.bundle.exists())

    def test_ambiguous_symlink_rejected(self):
        (self.pair / "guest/escape").symlink_to("Developer/../sentinel")
        self.run_cli("pack", "--pair", self.pair, "--output", self.bundle,
                     "--metadata-revision", REV, ok=False)

    def test_corrupt_qualified_artifact(self):
        (self.pair / "guest/boot/linux/kernel").write_bytes(b"bad")
        self.run_cli("pack", "--pair", self.pair, "--output", self.bundle,
                     "--metadata-revision", REV, ok=False)

    def test_archive_unknown_member_even_with_matching_new_pin(self):
        self.pack()
        path = self.bundle / (PAIR + "-guest.tar.xz")
        payload = self.top / "bad"
        payload.write_bytes(b"not allowed")
        with tarfile.open(path, "w:xz") as t:
            t.add(payload, arcname="../escape")
        def update(m):
            m["assets"]["guest"].update(size=path.stat().st_size, sha256=sha(path))
        self.rewrite_manifest(update)
        self.move_original()
        self.restore(ok=False)
        self.assertFalse(self.pair.exists())
        self.assertFalse((self.pair.parent / "escape").exists())

    def test_wrong_payload_hash_even_with_matching_new_pin(self):
        self.pack()
        def update(m):
            next(e for e in m["payload"] if e["path"] == "guest/sentinel")["sha256"] = "0" * 64
        self.rewrite_manifest(update)
        self.verify(ok=False)

    def test_archive_symlink_mismatch(self):
        self.pack()
        path = self.bundle / (PAIR + "-metadata.tar.xz")
        new = self.top / "altered.tar.xz"
        with tarfile.open(path, "r:xz") as src, tarfile.open(new, "w:xz") as dst:
            for item in src:
                if item.name == "bin/x86_64-aros-gcc":
                    item.linkname = "/etc/passwd"
                dst.addfile(item, src.extractfile(item) if item.isreg() else None)
        shutil.copyfile(new, path)
        self.rewrite_manifest(lambda m: m["assets"]["metadata"].update(
            size=path.stat().st_size, sha256=sha(path)))
        self.verify(ok=False)

    def test_manifest_rejects_symlink_parent(self):
        self.pack()
        def update(m):
            m["payload"].append({"path": "bin/x86_64-aros-gcc/evil", "part": "metadata",
                                 "mode": 0o644, "type": "file", "size": 0,
                                 "sha256": hashlib.sha256(b"").hexdigest()})
        self.rewrite_manifest(update)
        self.verify(ok=False)

    def test_publish_is_dry_run_and_explicit(self):
        self.pack()
        fake = self.top / "fake"
        fake.mkdir()
        log = self.top / "gh.log"
        (fake / "gh").write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$MOCK_LOG"\n')
        (fake / "gh").chmod(0o755)
        env = dict(os.environ, PATH=str(fake) + ":" + os.environ["PATH"], MOCK_LOG=str(log))
        common = ("--bundle", self.bundle, "--manifest-sha256", self.pin)
        self.run_cli("publish", *common, env=env)
        self.assertFalse(log.exists())
        self.run_cli("publish", *common, "--upload-draft", env=env, ok=False)
        self.assertFalse(log.exists())
        self.run_cli("publish", *common, "--upload-draft", "--reviewed-redistribution", env=env)
        text = log.read_text()
        self.assertIn("--draft", text)
        self.assertNotIn("--clobber", text)
        self.assertIn("JJDSNT/aros-sdk", text)

    def test_download_restore_with_mock_gh(self):
        self.pack()
        self.move_original()
        fake = self.top / "fake"
        fake.mkdir()
        (fake / "gh").write_text("""#!/usr/bin/env python3
import os, sys, shutil
from pathlib import Path
args = sys.argv[1:]
assert args[:2] == ['release', 'download']
assert args[args.index('--repo') + 1] == 'JJDSNT/aros-sdk'
directory = Path(args[args.index('--dir')+1])
for i, val in enumerate(args):
    if val == '--pattern':
        shutil.copyfile(Path(os.environ['MOCK_BUNDLE']) / args[i+1], directory / args[i+1])
""")
        (fake / "gh").chmod(0o755)
        env = dict(os.environ, PATH=str(fake) + ":" + os.environ["PATH"],
                   MOCK_BUNDLE=str(self.bundle))
        release = json.loads((self.bundle / "manifest.json").read_text())["release_tag"]
        self.run_cli("restore", "--release", release, "--download-dir", self.top,
                     "--manifest-sha256", self.pin, "--destination", self.pair, env=env)
        self.verify("--installed", self.pair)

    def test_installed_drift(self):
        self.pack()
        (self.pair / "guest/sentinel").write_bytes(b"drift")
        self.verify("--installed", self.pair, ok=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
