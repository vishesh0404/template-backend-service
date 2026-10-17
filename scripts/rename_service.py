"""Replace the template name after generating a product repository."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

TOKEN = "template-backend-service"
ALLOWED = (
    "pyproject.toml",
    "README.md",
    ".env.example",
    "Dockerfile",
    "app/core/config.py",
)


def rename_tree(root: Path, service_name: str) -> list[Path]:
    if not service_name or service_name == TOKEN or "/" in service_name:
        raise ValueError("service name must be a new repository name")
    changed: list[Path] = []
    for relative in ALLOWED:
        path = root / relative
        if not path.is_file():
            continue
        original = path.read_text(encoding="utf-8")
        updated = original.replace(TOKEN, service_name)
        if updated != original:
            path.write_text(updated, encoding="utf-8")
            changed.append(path)
    return changed


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rename a generated backend service")
    parser.add_argument("service_name")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    try:
        changed = rename_tree(Path(args.root), args.service_name)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    for path in changed:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
