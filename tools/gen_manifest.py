#!/usr/bin/env python3
"""Regenerate src/manifest.blood from resources/data.json.

Usage:
    python3 tools/gen_manifest.py

The bundled manifest is embedded as a raw Blood string so built binaries remain
standalone.  Replace resources/data.json with an upstream Sherlock snapshot
(and optionally bump MANIFEST_VERSION) before running this script.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "resources" / "data.json"
OUT_PATH = ROOT / "src" / "manifest.blood"
VERSION = "0.16.2"


def main() -> None:
    source = DATA_PATH.read_text(encoding="utf-8")
    data = json.loads(source)
    if not isinstance(data, dict):
        raise SystemExit("resources/data.json must contain a JSON object")
    if '"#' in source:
        raise SystemExit('resources/data.json contains "#, cannot embed with r#"..."#')
    count = sum(1 for key in data if key != "$schema")
    out = f'''/// Bundled Sherlock target manifest (generated from `resources/data.json`).
///
/// Regenerate with `python3 tools/gen_manifest.py` after updating the upstream
/// `sherlock_project/resources/data.json` snapshot.
namespace sherlock.manifest

/// Upstream Sherlock manifest version this snapshot came from.
pub const MANIFEST_VERSION: str = "{VERSION}"

/// Number of target entries in the bundled manifest (excluding `$schema`).
pub const BUNDLED_SITE_COUNT: u64 = {count}

/// Raw bundled target manifest JSON, embedded so built binaries stay standalone.
pub const BUNDLED_JSON: str = r#"{source}"#
'''
    OUT_PATH.write_text(out, encoding="utf-8")
    print(f"wrote {OUT_PATH.relative_to(ROOT)} ({count} sites)")


if __name__ == "__main__":
    main()
