# Changelog

## 0.1.1 — Blood 0.0.22 update

- Updated local toolchain, `package.lock`, CI, release, nightly, Docker and install docs to Blood `0.0.22`.
- Update checks now compare semantic versions, so carrying an unreleased newer version does not suggest downgrading.
- Re-verified full test suite and refreshed benchmark results on Blood `0.0.22`.

## 0.1.0 — initial public Blood port

- Native Blood implementation of Sherlock 0.16.2 workflows with 596-target embedded manifest.
- Concurrent streaming probe scheduler with live result output, bounded workers, per-host rate limiting, retries and `Retry-After` support.
- Native HTTP transport plus optional curl transport for proxies (HTTP/HTTPS/SOCKS), IPv6/system TLS, automatic fallback and response decompression (gzip/deflate/brotli).
- Verdict parity: `status_code`, `message`, `response_url`, combined modes, `errorCode`, `errorMsg`, `urlProbe`, `regexCheck` (with PCRE fallback), WAF fingerprints, NSFW and exclusions.
- Reports: TXT, CSV, XLSX, self-contained HTML (filters/search/evidence), JSON and streaming JSONL.
- CLI: config/profiles, tags/presets, result + manifest cache, progress/dashboard mode, explanation evidence, shell completions, man page, `--doctor`, `--check-sites`, exit-code policies.
- Graceful SIGINT/SIGTERM handling with partial results flushed to reports.
- GitHub Actions CI, release packaging, Dockerfile, installer script and nightly live regression workflow.
