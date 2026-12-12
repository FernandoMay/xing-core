"""Read-only, deterministic repository operations for XING agents."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

_DEFAULT_EXCLUDED = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".mypy_cache", "build", "dist"}
_DEFAULT_MAX_FILE_BYTES = 1_048_576


def audit_utf8(root: str | Path, *, max_file_bytes: int = _DEFAULT_MAX_FILE_BYTES) -> dict[str, Any]:
    """Scan regular files under *root* without modifying them.

    Binary files, symlinks, and files larger than max_file_bytes are skipped.
    Text files are decoded strictly as UTF-8 and hashed using their original bytes.
    Results are sorted by relative POSIX path for reproducibility.
    """
    base = Path(root).expanduser().resolve(strict=True)
    if not base.is_dir():
        raise NotADirectoryError(str(base))
    if max_file_bytes <= 0:
        raise ValueError("max_file_bytes must be positive")

    files: list[dict[str, Any]] = []
    issues: list[dict[str, str]] = []
    skipped = 0

    for path in sorted(base.rglob("*"), key=lambda item: item.relative_to(base).as_posix()):
        relative = path.relative_to(base)
        if any(part in _DEFAULT_EXCLUDED for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file():
            continue
        try:
            size = path.stat().st_size
            if size > max_file_bytes:
                skipped += 1
                continue
            raw = path.read_bytes()
        except OSError as exc:
            issues.append({"path": relative.as_posix(), "error": f"read_error:{type(exc).__name__}"})
            continue

        if b"\x00" in raw:
            skipped += 1
            continue

        digest = hashlib.sha256(raw).hexdigest()
        try:
            raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            issues.append({
                "path": relative.as_posix(),
                "error": "invalid_utf8",
                "byte_offset": str(exc.start),
                "sha256": digest,
            })
            continue

        files.append({"path": relative.as_posix(), "size_bytes": size, "sha256": digest})

    read_errors = len([item for item in issues if item["error"].startswith("read_error")])
    invalid_utf8 = len([item for item in issues if item["error"] == "invalid_utf8"])
    manifest = "\n".join(f"{item['path']}:{item['sha256']}" for item in files)
    # Full issue detail is part of the digest: equal scan_id implies an equal report.
    issue_manifest = json.dumps(issues, sort_keys=True, ensure_ascii=False)
    scan_digest = hashlib.sha256((manifest + "\n--issues--\n" + issue_manifest).encode("utf-8")).hexdigest()
    return {
        "root": str(base),
        "files_scanned": len(files) + len(issues),  # every file we attempted to read
        "utf8_compliant": len(files),
        "issues_found": len(issues),
        "read_errors": read_errors,
        "invalid_utf8_files": invalid_utf8,
        "skipped_files": skipped,
        "files": files,
        "issues": issues,
        "scan_id": f"sha256:{scan_digest}",
    }
