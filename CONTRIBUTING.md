# Contributing to Sherlock Blood

Thanks for helping improve the Sherlock Blood. This is an experimental
project, so clear, focused changes and test evidence are especially valuable.

## Development setup

Prerequisites:
- Blood `0.0.22` (`$HOME/.blood/bin` on PATH)
- Clang 16+
- macOS 15+ arm64, Linux x86-64-v3, or Linux arm64

```sh
blood pkg fetch
blood check
blood test
blood lint src/*.blood
blood build sherlock.main -o sherlock
./sherlock --version
```

Dependencies are pinned in `package.lock` (http/http.tls, regex, zip and their
transitive packages). Avoid editing `package.lock` manually; use `blood pkg ...`.

## Project map

- `src/main.blood` — host wiring and live HTTP reactor configuration
- `src/app.blood` — CLI run loop, terminal output, report dispatch
- `src/cli.blood` — flag parsing, validation, help/usage
- `src/model.blood` — shared data types
- `src/sites.blood` — manifest JSON parser, validation, URL/regex gates
- `src/check.blood` — pure verdict rules and WAF fingerprints
- `src/probe.blood` — batch HTTP probing, redirects, HEAD fallback, dumps
- `src/sources.blood` — manifest sources, exclusions, filtering, update notice
- `src/users.blood` — input files/stdin, wildcards, proxy redaction
- `src/report.blood` — TXT/CSV/XLSX/HTML/JSON writers and filename safety
- `src/transport.blood` — optional curl backend for proxies/IPv6/system TLS
- `src/output.blood` — live text/JSONL result formatting and progress lines
- `src/cache.blood` — JSONL result cache/resume storage
- `src/config.blood` — TOML config and profile loader
- `src/manifest.blood` — generated embedded manifest; do not edit by hand
- `tests/` — unit and stubbed end-to-end test suites
- `resources/` — upstream `data.json` snapshot and `data.schema.json`
- `tools/` — manifest generator and benchmark harness
- `docs/` — benchmark details and documentation

## Making changes

1. Fork the repository and create a branch such as `fix/head-fallback` or
   `feat/proxy-support`.
2. Keep changes consistent with Blood idiom:
   - `let` is mutable by default (no `let mut`)
   - functions declare `needs { ... }` and `fails { ... }`
   - prefer local, explicit errors over catch-alls
   - run `blood check`, `blood test`, and `blood lint src/*.blood`
3. Add or update tests under `tests/` for behavior changes. Offline HTTP tests can use
   `http.Client.Stub` / `http.ClientStubConfig` without network access.
4. For target-data updates, update `resources/data.json` from upstream Sherlock, then
   regenerate the embedded source:
   ```sh
   python3 tools/gen_manifest.py
   ```
   Do not hand-edit `src/manifest.blood`.
5. For user-facing CLI or report behavior, update the README and relevant tests.
6. Open a pull request using the repository template. Include the commands you ran and
   observed results.

## Reporting bugs

Use the bug report template and include:
- Blood version (`blood --version`) and OS/architecture
- exact command and manifest (if custom)
- expected vs actual behavior
- relevant stderr/stdout with secrets redacted (especially proxy credentials or
  private manifests)

Please do not include real private usernames or sensitive target data in public issues.

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). Be respectful,
assume good intent, and keep feedback technical and constructive.

## License

By contributing, you agree that your contributions are licensed under the MIT License
(see [LICENSE](LICENSE)).
