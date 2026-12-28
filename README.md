<div align="center">
  <img src="./Sherlock_Blood_Hero.png" alt="Sherlock Blood — native username search across social networks" width="100%" />
</div>

<div align="center">

# Sherlock · Blood

[![BloodPkg](https://bloodpkg.org/badge/irazasyed/sherlock-blood.svg)](https://bloodpkg.org/pkg/irazasyed/sherlock-blood/)

**Hunt usernames across 596 social networks — at native speed.**

An experimental native port of [Sherlock](https://github.com/sherlock-project/sherlock),
written in the [Blood programming language](https://github.com/anomalyco/blood).

![Status: Experimental](https://img.shields.io/badge/status-experimental-orange)
![Language: Blood](https://img.shields.io/badge/language-Blood-7c3aed)
![Targets: 596](https://img.shields.io/badge/targets-596-blue)
![Runtime: Native binary](https://img.shields.io/badge/runtime-native%20binary-success)
![License: MIT](https://img.shields.io/badge/license-MIT-green)

[Quick start](#quick-start) · [CLI reference](#cli-reference) · [Comparison](#sherlock-blood-vs-upstream-sherlock) · [Benchmarks](#benchmarks) · [Contributing](CONTRIBUTING.md)

</div>

---

## Overview

Sherlock Blood is a single native binary that checks whether a username exists on
hundreds of social networks. It embeds the target manifest, streams each result to your
terminal as soon as it arrives, applies Sherlock's detection rules, and exports polished
reports.

It is also an experiment in building a real-world, network-heavy CLI in **Blood** — a
young systems language with a zero-runtime, ownership-checked model.

**Why it stands out**

- **Fast by design** — ~5 ms cold start, no interpreter boot; ~21–31 ms for a 100-site
  local scan and ~97 ms for 500 sites.
- **Live results, not batch waits** — a bounded worker pool prints every site the moment
  it finishes, with live progress + ETA counters on by default (and a dashboard mode).
- **596 targets embedded** — works out of the box, plus remote refresh, exclusions,
  custom manifests, PR manifests, and manifest/result caches.
- **Resilient transport** — native Blood HTTP reactor with gzip/deflate/brotli decoding,
  retries with `Retry-After`, per-host rate limiting, and optional curl transport for
  HTTP/HTTPS/SOCKS proxies, IPv6, and system TLS (`--transport auto` falls back).
- **Rich reports** — TXT, CSV, XLSX, self-contained interactive HTML, JSON, and
  streaming JSONL with evidence snippets.
- **Operator-friendly CLI** — config profiles, tag presets, shell completions, man page,
  `--doctor`, `--check-sites`, CI exit-code policies, and graceful Ctrl-C partial runs.

> [!WARNING]
> **Experimental project using Blood.** Blood is pre-alpha (`0.0.22`), and its TLS and
> cryptography packages are unaudited. This port is intended for experiments, research,
> and contribution to the Blood ecosystem — not for production security workflows.
> See [Known limitations](#known-limitations).

## Sherlock Blood vs upstream Sherlock

| Area | Sherlock Blood (this repo) | Upstream Python Sherlock |
| --- | --- | --- |
| Runtime | Native Blood binary; no interpreter or runtime deps | Python 3.9+ plus pandas/openpyxl/requests stack |
| Cold start | **~5 ms** | ~0.7 s |
| 100-site local scan | **~21–31 ms** | ~736–740 ms |
| Output timing | **Streams each result in completion order** + progress/dashboard | Prints after ordered future waits; no progress |
| Manifest | Embedded 596-target snapshot, remote refresh, local/URL/PR sources, `--manifest-cache` | Downloads/bundles data.json each run; local/URL/PR sources |
| Proxy | HTTP/HTTPS/SOCKS via curl transport, redacted banner | HTTP/HTTPS/SOCKS via requests/PySocks |
| Transport | Native Blood HTTP + `--transport native\|curl\|auto`; system TLS/IPv6 via curl | requests/urllib3 + OpenSSL/certifi |
| Compression | gzip, deflate, brotli (native); `--compressed` for curl | gzip/deflate via urllib3; brotli only if extra installed |
| Retries / backoff | **Configurable retries, exponential-ish delay, `Retry-After`** | No built-in probe retries |
| Per-host rate limiting | **`--rate-limit-ms` per origin** | None built in |
| Ctrl-C / partial runs | **Graceful SIGINT/SIGTERM; partial results saved to reports/cache** | Abrupt `_exit(130)` |
| Result cache / resume | **`--cache FILE` JSONL cache** | None |
| Reports | TXT, CSV, XLSX, **HTML**, **JSON**, **JSONL** | TXT, CSV, XLSX |
| HTML report | Self-contained summary, filters, search, evidence snippets | None |
| Structured output | **`--format json`, `--format jsonl`, `--quiet`** | None |
| Evidence / explanation | First ~180 chars of response stored; `--explain` shows evidence | Raw response dump only (`--dump-response`) |
| Config file / profiles | **TOML config + `[profile.NAME]`** | CLI flags only |
| Shell completions / man page | **`--completion bash\|zsh\|fish`, `--man`** | None |
| Tag filters / presets | **`--tag`, `--exclude-tag`** (built-in coding/gaming/music/video/social/forums/adult + manifest tags) | `--site` and `--nsfw` only |
| Diagnostics | **`--doctor` environment checks, `--check-sites` live positive/negative health checks** | Test suite only |
| CI exit policies | **`--fail-if-found` (2), `--fail-if-all-failed` (4)** | Exit 0/1 only |
| Update check | Own repo release endpoint, silent on rate limits/errors | Upstream repo endpoint, prints diagnostics on failure |
| Safety | Path-safe filenames, formula-safe CSV/XLSX, URL host checks | Same baseline protections |
| Username scheduling | Sites concurrent; usernames sequential | Sites concurrent (20 threads); usernames sequential |
| Portability | macOS 15+ arm64, Linux x86-64-v3/arm64; Docker image | Cross-platform Python incl. Windows |
| Maturity | Experimental; Blood `0.0.22` pre-alpha / unaudited TLS | Mature, production-used project |

## Quick start

### Prerequisites

- **Blood `0.0.22`**
- **Clang 16 or newer** (`$BLOOD_CC` supported)
- Supported hosts: macOS 15+ on arm64, Linux x86-64-v3, or Linux arm64
- Optional: `curl` for proxy / curl transport / system TLS fallback

No Python runtime is needed for the built binary.

### Install Blood

```sh
curl -fsSL https://raw.githubusercontent.com/anomalyco/blood/HEAD/tools/install/install.sh | sh -s -- --version 0.0.22
export PATH="$HOME/.blood/bin:$PATH"
blood --version
```

### Get, build, and run

```sh
git clone https://github.com/irazasyed/sherlock-blood.git
cd sherlock-blood

blood pkg fetch          # fetch pinned dependencies from package.lock
blood check              # type, ownership, and effects checks
blood test               # 71 tests
blood build sherlock.main -o sherlock
./sherlock --help
```

First scan:

```sh
./sherlock alice
```

### Install a release binary / Docker

```sh
# Once release binaries are published by the Release workflow:
curl -fsSL https://raw.githubusercontent.com/irazasyed/sherlock-blood/main/install.sh | sh

# Or build a container locally:
docker build -t sherlock-blood .
docker run --rm sherlock-blood --help
```

## Usage

### Common recipes

```sh
# One username across all bundled targets (NSFW skipped by default)
./sherlock alice

# Show found + not-found + blocked + unknown results
./sherlock --site GitHub --site GitLab --print-all alice

# Wildcard expansion: alice_bob, alice-bob, alice.bob
./sherlock 'alice{?}bob'

# Live progress / dashboard line + evidence snippets
./sherlock --progress --explain alice
./sherlock --dashboard --site GitHub alice

# Machine-readable output for automation
./sherlock --format json --site GitHub alice
./sherlock --format jsonl --site GitHub --quiet alice

# CI exit codes: 2 if any profile found, 4 if every query failed
./sherlock --fail-if-found --site GitHub alice

# Read usernames from a file (or stdin with --input-file -)
./sherlock --input-file users.txt --txt --csv --xlsx --html --folderoutput reports/

# Single-username report to an explicit file
./sherlock --txt --output alice.txt alice
./sherlock --format json --output alice.json alice

# Proxy through HTTP/HTTPS/SOCKS (uses curl transport)
./sherlock --proxy socks5://127.0.0.1:1080 --site GitHub alice

# Transport + resilience controls
./sherlock --transport auto --retries 2 --retry-backoff-ms 500 --rate-limit-ms 100 alice
./sherlock --workers 40 --timeout 15 alice

# Tags/presets
./sherlock --tag coding --tag social --exclude-tag adult alice

# Cache results + manifest for faster repeat runs / resume
./sherlock --cache .sherlock-cache.jsonl --manifest-cache .sherlock-manifest.json alice
./sherlock --cache .sherlock-cache.jsonl --refresh alice

# Local config + profile
./sherlock --config ~/.config/sherlock-blood.toml --profile quick alice

# Diagnostics and live target checks
./sherlock --doctor
./sherlock --check-sites --site GitHub --site GitLab --limit 10

# Custom manifest: local path, HTTPS URL, or GitHub PR number on irazasyed/sherlock-blood
./sherlock --json resources/data.json --ignore-exclusions alice
./sherlock --json 1234 alice

# Shell integration
./sherlock --completion bash > sherlock.bash
./sherlock --man > sherlock.1
```

Sample output:

```text
🕵️ Sherlock 🩸 Blood

[*] Checking username alice on 596 targets:

[+] GitHub: https://www.github.com/alice
[+] GitLab: https://gitlab.com/alice

[*] Search completed with 2 results
```

In an interactive terminal a single compact progress line updates below results:

```text
  Scanning 94/559 · 3 found · ETA 10s
```


### CLI reference

| Option | Description |
| --- | --- |
| `-h`, `--help` | Show usage/help. |
| `--version` | Print `Sherlock v0.1.1` (port release; bundled manifest tracks upstream `0.16.2`). |
| `-v`, `-d`, `--debug`, `--verbose` | Show timing and verbose output. |
| `--site SITE` | Limit to listed sites (repeatable, case-insensitive, typo suggestions). |
| `--tag TAG` / `--exclude-tag TAG` | Filter by built-in presets or manifest tags (`coding`, `gaming`, `music`, `video`, `social`, `forums`, `adult`, `all`). |
| `--print-all` | Show not-found, illegal, unknown, and WAF-blocked sites. |
| `--print-found` | Show found sites (default; compatibility flag). |
| `--txt`, `--csv`, `--xlsx`, `--html` | Write report format(s). |
| `--format text\|json\|jsonl` | Human text, final JSON object, or streaming JSON lines. |
| `--jsonl` | Alias for `--format jsonl`. |
| `-q`, `--quiet` | Suppress human terminal output (reports/machine output still work). |
| `--explain` | Append response evidence snippets to result lines. |
| `-o`, `--output FILE` | Write single-username report to `FILE`. |
| `-fo`, `--folderoutput DIR` | Write per-username reports into `DIR` (created recursively). |
| `--filename-prefix PREFIX` | Prefix generated report filenames. |
| `-j`, `--json SOURCE` | Load a local manifest path, HTTP(S) URL, or GitHub PR number. |
| `--local`, `-l` | Force embedded manifest; skip remote manifest/exclusions. |
| `--nsfw` | Include NSFW targets (explicit `--site` requests are kept). |
| `--ignore-exclusions` | Skip upstream false-positive exclusions. |
| `--input-file FILE` | Read usernames line-by-line (`-` for stdin; blanks/`#` comments skipped). |
| `--timeout SECONDS` | Per-request timeout; finite positive number (default `60`). |
| `--workers N`, `--concurrency N` | Maximum concurrent site workers (default `40`). |
| `--retries N` | Retry transient failures/statuses (`408,425,429,500,502,503,504`, timeouts/connects). |
| `--retry-backoff-ms N` | Base retry delay in ms (default `250`; honors `Retry-After`). |
| `--rate-limit-ms N` | Minimum spacing between requests to the same origin. |
| `--transport MODE` | `native` (default), `curl`, or `auto` (native → curl fallback). |
| `-p`, `--proxy URL` | Proxy URL (HTTP/HTTPS/SOCKS via curl); credentials redacted in output. |
| `--cache FILE` | Read/write JSONL result cache; skips already-cached username/site probes. |
| `--manifest-cache FILE` | Cache the remote manifest body on disk. |
| `--refresh` | Ignore cached results/manifest and refetch. |
| `--progress` | Force live progress counter line on stderr (default-on in text mode). |
| `--no-progress` | Disable the default progress line. |
| `--dashboard`, `--tui` | Dashboard-style live progress line. |
| `--fail-if-found` | Exit `2` when any profile is claimed. |
| `--fail-if-all-failed` | Exit `4` when every query for a username failed. |
| `--config FILE` | Load defaults from a TOML config file (default `~/.config/sherlock-blood.toml`). |
| `--profile NAME` | Select `[profile.NAME]` section from config. |
| `--doctor` | Check embedded/remote manifests, exclusions, curl availability. |
| `--check-sites` | Probe claimed + synthetic unclaimed usernames per target. |
| `--limit N` | Target cap for `--check-sites` (default `20`). |
| `--completion SHELL` | Print bash, zsh, or fish completion script. |
| `--man` | Print roff man page. |
| `--dump-response` | Print every probed response and verdict. |
| `--browse`, `-b` | Open claimed profiles in the platform browser launcher. |
| `--no-color` | Disable ANSI colors. |

Positional arguments are usernames. Use `--` to pass usernames starting with `-`.
Set `SHERLOCK_DISABLE_UPDATE_CHECK=1` to skip the best-effort update notice.

### Reports

| Format | Behavior |
| --- | --- |
| TXT | Claimed profile URLs + `Total Websites Username Detected On : N`. |
| CSV | Header `username,name,url_main,url_user,exists,http_status,response_time_s`; claimed rows by default, all with `--print-all`; formula-injection protected. |
| XLSX | Minimal SpreadsheetML workbook (`sheet1`) with numeric HTTP/time cells. |
| HTML | Self-contained dark report: summary cards, status filter buttons, live text search, links, and expandable evidence snippets. |
| JSON / JSONL | Structured result objects including `username`, `site`, URLs, `status`, `http_status`, `query_time_ms`, `context`, and `evidence`. |

Result filenames strip path separators, reject invalid names, and detect collisions before
searching. `--output` is a literal path.

### Config file

```toml
# ~/.config/sherlock-blood.toml
timeout = 30
concurrency = 20
retries = 2
format = "text"
print_all = true

[profile.quick]
timeout = 8
concurrency = 8
format = "jsonl"
```

Use `--profile quick` to apply the profile section after global defaults. CLI flags
always win over config values.

### Exit codes

- `0` — completed (even with zero matches or all probes failed unless exit policy requested).
- `1` — invalid CLI/config, missing usernames/sites, bad input, report/cache write failure.
- `2` — `--fail-if-found` and at least one profile claimed.
- `4` — `--fail-if-all-failed` and every non-illegal query failed.

## How it works

- **`src/main.blood`** wires `std.sys.Host`, `PoolTasks`, DNS lookup and a pooled
  `http.Client.Reactor` with cleartext HTTP and private-IP dialing enabled for upstream
  parity.
- **`src/probe.blood`** runs a bounded scoped worker pool: each worker probes one site
  at a time, follows redirects, retries `HEAD` as `GET` on `405`/`501`, interpolates JSON
  payloads, applies per-origin spacing, retries transient failures/status codes with
  `Retry-After`, maps errors, records evidence snippets, and streams completion events
  over a channel.
- **`src/transport.blood`** provides the optional curl backend (`curl -i` parsing, proxy
  flags, `--compressed`, system TLS, IPv6) used by proxy mode or `--transport curl/auto`.
- **`src/check.blood`** holds pure verdict rules and WAF fingerprints ported from
  upstream, independently testable without sockets.
- **`src/sites.blood` / `src/sources.blood`** parse, validate, filter and fetch manifests.
  Invalid entries are skipped with warnings; remote manifests follow redirects, can be
  cached, and fall back to the embedded snapshot.
- **`src/output.blood`** formats live text/JSONL lines, evidence explanations and
  progress/dashboard lines.
- **`src/report.blood`** writes TXT/CSV/XLSX/HTML/JSON reports; **`src/cache.blood`**
  persists JSONL result caches; **`src/config.blood`** parses TOML defaults/profiles.
- **`src/manifest.blood`** is generated from `resources/data.json` and embeds 596
  targets.
- **Graceful cancellation:** SIGINT/SIGTERM watchers cancel the scoped worker pool,
  flush partial results, and allow reports/cache writes to complete.

Blood idioms worth exploring: `@derive` data types, `needs`/`fails` effect rows,
`provide` service wiring, `std.json.Doc`, `http.Client.Stub` offline tests, scoped tasks
with channels, `Shared<Mutex<...>>` queues, `std.compress` + `brotli`, and
`std.r#test.TempDir`.

### Library use in Blood

The engine modules are public Blood APIs (`sherlock.sites`, `sherlock.check`,
`sherlock.probe`, `sherlock.report`, `sherlock.cache`, `sherlock.sources`). A Blood
program with this package as a dependency can parse manifests, run probes, classify
responses, or write reports directly without spawning the CLI.

## Project structure

```text
.
├── package.blood / package.lock   Blood package manifest and pinned dependencies
├── src/                           Blood sources (entry: sherlock.main)
│   ├── main.blood                 Host wiring: live HTTP reactor + CLI entry
│   ├── app.blood                  Orchestration, output modes, reports, diagnostics
│   ├── cli.blood                  Flag parser, validation, completions, man page
│   ├── model.blood                Site, SiteResult, QueryStatus, manifest models
│   ├── sites.blood                Manifest parser/validation, URL and regex gates
│   ├── check.blood                Verdict rules and WAF fingerprints
│   ├── transport.blood            Optional curl transport + response parsing
│   ├── probe.blood                Worker pool, retries, rate limits, streaming, signals
│   ├── output.blood               Live text/JSONL formatting + progress lines
│   ├── sources.blood              Manifest sources, exclusions, filtering, update notice
│   ├── users.blood                Input files/stdin, wildcards, proxy redaction
│   ├── report.blood               TXT/CSV/XLSX/HTML/JSON writers
│   ├── cache.blood                JSONL result cache/resume storage
│   ├── config.blood               TOML config profiles loader
│   └── manifest.blood             Generated embedded manifest (596 targets)
├── tests/                         Blood test suites (`*_tests.blood`)
├── resources/                     Upstream manifest snapshot + JSON schema
├── tools/                         Manifest generator + benchmark harness
├── benchmarks/                    Raw benchmark JSON results
├── docs/BENCHMARKS.md             Benchmark methodology and commands
├── .github/                       CI, release, nightly workflows + templates
├── Dockerfile                     Multi-stage container build
├── install.sh                     Release binary installer
├── CONTRIBUTING.md / CODE_OF_CONDUCT.md / SECURITY.md
├── CHANGELOG.md
├── Sherlock_Blood_Hero.png        README hero image
├── README.md
└── LICENSE
```

## Building and testing

Requires Blood `0.0.22` and Clang 16+.

```sh
blood pkg fetch          # pinned deps from package.lock
blood check              # compile/type/ownership/effect checks
blood test               # 71 tests
blood lint src/*.blood   # project lint
blood build sherlock.main -o sherlock
./sherlock --version
```

Pinned dependencies:
- `http.tls` / `http` — HTTP client/reactor and TLS transport
- `regex` — `regexCheck` validation with PCRE fallback for lookaround patterns
- `zip` — deterministic ZIP writer used by XLSX reports
- `brotli` — Brotli response decoding

### Regenerating the bundled manifest

```sh
cp ../sherlock/sherlock_project/resources/data.json resources/data.json
python3 tools/gen_manifest.py   # updates src/manifest.blood (596 targets)
```

### Custom manifests and exclusions

- Default online manifest: `https://data.sherlockproject.xyz` (HTTP redirects followed;
  falls back to embedded snapshot with a warning).
- Upstream exclusions are applied unless `--local`, `--ignore-exclusions`, or cached
  `--site` overrides match case-insensitively.
- `--json` accepts a local path, HTTP(S) URL, or all-digit PR number for
  `irazasyed/sherlock-blood`.
- Remote manifest can be cached with `--manifest-cache FILE`; `--refresh` refetches.
- Manifest schema: [`resources/data.schema.json`](resources/data.schema.json).

## Benchmarks

**Fast by default.** The native binary starts in roughly **5 ms** versus about
**0.7 s** for upstream Python Sherlock, and finishes a local 100-site scan in
**~21–31 ms** depending on simulated latency. That is **~131–135x faster cold start**
and **~24–34x faster end-to-end** on 100-site workloads (~10x at 500 sites) below.

Measured on Apple M1 (arm64), macOS 27.2.1, Blood `0.0.22`, Python `3.14.10`, upstream
Sherlock `d8fff1a` (`0.16.2`). Median end-to-end wall time, local HTTP/1.1 server, remote
update checks disabled for both tools, exclusions ignored:

| Workload | Blood | Upstream Python | Speedup |
| --- | ---: | ---: | ---: |
| Cold start (`--version`) | **5.0–5.2 ms** | 682–683 ms | **131–135x** |
| 100 sites, 0 ms latency | **21.5 ms** | 735.7 ms | **34.2x** |
| 100 sites, 5 ms latency | **30.8 ms** | 739.9 ms | **24.1x** |
| 500 sites, 5 ms latency | **97.4 ms** | 928.9 ms | **9.5x** |

Network-bound live scans converge toward DNS/TLS/network latency; the biggest win is
instant startup plus local processing far sooner. Full methodology, raw JSON, and
reproduction commands live in [`docs/BENCHMARKS.md`](docs/BENCHMARKS.md).

## Known limitations

- **Experimental Blood project.** Blood `0.0.22` is pre-alpha; its TLS and crypto
  libraries are unaudited. Expect API and toolchain changes.
- **Proxy/curl transport requires `curl`** installed on the system; proxy feature uses
  it for HTTP/HTTPS/SOCKS, system TLS and IPv6. Native transport is IPv4-only and
  cleartext/HTTPS is handled by Blood's pre-alpha TLS.
- **XLSX is minimal.** Inline-string cells; no styles or hyperlink formulas.
- **Dashboard is non-interactive.** `--dashboard`/`--progress` show live counters and
  streamed results, not a full-screen interactive TUI.
- **Usernames are processed sequentially.** Sites run in a bounded concurrent pool per
  username; reports and live streams stay per-username deterministic.
- **No manifest signing.** Remote manifest caching and embedded fallback exist, but
  manifests are not cryptographically signed.
- **Update check is best-effort** against `irazasyed/sherlock-blood` releases; failures
  and API rate limits are silent. Set `SHERLOCK_DISABLE_UPDATE_CHECK=1` to skip it.

## Responsible use

Sherlock is for checking public usernames and open-source intelligence research. Use
it only where you have permission and in compliance with applicable laws and each
site's terms of service. Do not use it for harassment, stalking, or unauthorized
access. You are responsible for how you use the results.

## Contributing

Contributions are welcome — especially Blood idioms, tests, detection-rule fixes,
proxy/transport improvements, and docs. Start with [CONTRIBUTING.md](CONTRIBUTING.md):

1. Fork and create a focused branch.
2. Run `blood check`, `blood test`, and `blood lint src/*.blood`.
3. Keep target-data changes aligned with upstream Sherlock's manifest rules.
4. Open a pull request with a short summary and test evidence.

## License & credits

MIT — see [LICENSE](LICENSE). Original Sherlock is Copyright (c) 2019 Sherlock Project
and contributors. This Blood port follows the same license and is not affiliated with
or endorsed by the upstream Sherlock maintainers.
