"""Offline contract for the npm artifact's root-context preview image."""

import json
from pathlib import Path
import shlex
import unittest


ROOT = Path(__file__).resolve().parents[1]
IGNORE = ROOT / "preview/Dockerfile.dockerignore"
DOCKERFILE = ROOT / "preview/Dockerfile"
LOCAL_DENY = [
    "**/.git",
    "**/.env",
    "**/.env.*",
    "**/.ssh",
    "**/*.pem",
    "**/*.key",
    "**/*.p12",
    "**/*.pfx",
    "**/node_modules",
    "**/.venv",
    "**/__pycache__",
    "**/.ruff_cache",
    "**/.pytest_cache",
    "**/.cache",
    "**/*.log",
    "**/*.tgz",
]


def expected_rules(manifest, root):
    files = set()
    negatives = []
    for path in manifest["files"]:
        if path.startswith("!"):
            negatives.append(path[1:])
        else:
            files.add(path)
    prepare = shlex.split(manifest["scripts"]["prepare"])
    if len(prepare) != 2 or prepare[0] != "node":
        raise ValueError("review preview packaging inputs for changed prepare script")
    files.update({
        "package.json", "package-lock.json", ".gitignore", ".npmignore",
        "preview/smoke.sh", prepare[1],
    })
    parents = set()
    directories = set()
    for path in files:
        source = root / path
        if not source.exists():
            raise ValueError(f"missing packaging input: {path}")
        if source.is_dir():
            directories.add(path)
        parents.update(p.as_posix() for p in Path(path).parents if p != Path("."))
    rules = ["**"]
    for path in sorted(files | parents):
        rules.append("!" + path)
        if path in directories:
            rules.append("!" + path + "/**")
        elif path in parents:
            rules.append(path + "/**")
    return rules + negatives + LOCAL_DENY


def context_contract(manifest, dockerfile, ignore, root):
    local_copy = []
    for line in dockerfile.splitlines():
        if line.strip().lower().startswith(("copy ", "add ")):
            parts = shlex.split(line)
            if not any(p.startswith("--from=") for p in parts):
                local_copy.append(parts[1:])
    if local_copy != [
        ["package.json", "package-lock.json", "./"], [".", "."],
        ["preview/smoke.sh", "./smoke.sh"],
    ]:
        raise ValueError("review context for changed local build inputs")
    rules = [line.strip() for line in ignore.splitlines()
             if line.strip() and not line.startswith("#")]
    if rules != expected_rules(manifest, root):
        raise ValueError("context must match package files and packaging inputs")


class PreviewContextTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "package.json").read_text())
        self.dockerfile = DOCKERFILE.read_text()
        self.ignore = IGNORE.read_text() if IGNORE.exists() else ""

    def test_exact_repository_contract(self):
        context_contract(self.manifest, self.dockerfile, self.ignore, ROOT)

    def test_rejects_missing_prepare_or_manifest_input(self):
        for line in ("!scripts/prepare-hooks.mjs", "!apps/remotion/package.json"):
            with self.subTest(line=line), self.assertRaises(ValueError):
                context_contract(self.manifest, self.dockerfile,
                                 self.ignore.replace(line + "\n", ""), ROOT)

    def test_rejects_parent_reopen_without_deny(self):
        with self.assertRaises(ValueError):
            context_contract(self.manifest, self.dockerfile,
                             self.ignore.replace("docs/**\n", ""), ROOT)

    def test_rejects_secret_reinclude_and_new_copy(self):
        with self.assertRaises(ValueError):
            context_contract(self.manifest, self.dockerfile,
                             self.ignore + "!packages/extension/.env\n", ROOT)
        with self.assertRaises(ValueError):
            context_contract(self.manifest, self.dockerfile + "\nCOPY docs/ ./docs/\n",
                             self.ignore, ROOT)


if __name__ == "__main__":
    unittest.main()
