#!/usr/bin/env python3
"""Run the upstream Python Sherlock CLI with its update check stubbed.

Benchmark-only helper: keeps startup/probing/printing behavior identical while
removing the GitHub API call that otherwise adds variable internet latency.

Environment:
    SHERLOCK_UPSTREAM  path to the upstream sherlock repository checkout
"""
from __future__ import annotations

import json
import os
import sys


def main() -> None:
    upstream = os.environ.get("SHERLOCK_UPSTREAM")
    if not upstream:
        raise SystemExit("SHERLOCK_UPSTREAM is not set")
    sys.path.insert(0, upstream)

    import requests
    import sherlock_project.sherlock as upstream_main

    original_get = requests.get

    class ReleaseResponse:
        status_code = 200
        text = json.dumps({"tag_name": "v0.16.2", "html_url": ""})

    def patched_get(url, *args, **kwargs):
        if str(url) == "https://api.github.com/repos/sherlock-project/sherlock/releases/latest":
            return ReleaseResponse()
        return original_get(url, *args, **kwargs)

    requests.get = patched_get
    sys.argv = ["sherlock", *sys.argv[1:]]
    upstream_main.main()


if __name__ == "__main__":
    main()
