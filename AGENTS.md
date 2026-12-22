# Cowrie-X: Agent Context & Development Handoff

Last updated: 2026-12-22. Verified against v0.5.5 on the canonical repository `https://github.com/zis3c/Cowrie-X`, published on PyPI as `cowrie-x 0.5.5` (119 tests, 100% statement coverage, 95% CI gate; CI green on Python 3.11/3.12/3.13). `main` also includes merged Dependabot GitHub Actions bumps (#1–#10). Read this first, then run `git log --oneline -5` and `git status --short` before trusting any status claim below.

## 1. Project Identity & Vision

- **Project Name:** `cowrie-x` (Python package: `cowriex`, CLI: `cowrie-x`)
- **Repository Location:** `<repo-root>` (standalone repository; keep private notes, screenshots, and personal data out of it)
- **License:** MIT
- **Mission:** A lightweight, standalone, open-source **AsyncSSH honeypot** inspired by Cowrie's interaction model, enhanced with native **HASSH client fingerprinting**, **homoglyph-normalized MITRE ATT&CK mapping**, **IsolationForest anomaly detection**, **evidence-based session risk scoring (0–100)**, and an optional **hybrid LLM Virtual File System (VFS)**.
- **Core Design Rule:** **Pure sensor only.** No web dashboard, no Admin REST API, no mobile app, no mandatory Redis/ClickHouse/cloud vendor lock-in. A user must always be able to run `cowrie-x run` or `docker compose up` with zero external services and get structured JSONL logs + TTY session recordings out of the box.

## 2. Hard Boundaries (Never Violate)

- **Zero brand leakage:** Do not introduce private project names, institution names, student IDs, personal emails, staging URLs, or report references anywhere in code, configs, tests, docs, or git history. (Public author credit is `Cowrie-X contributors` in `pyproject.toml` and `LICENSE`.)
- **Zero-dependency default:** Optional integrations stay **opt-in** via `configs/cowrie-x.yaml` or environment variables: LLM fallback (`[llm]` extra), GeoIP2 (`[geoip]` extra), Webhook, Syslog, Sandbox, HTTP/DNS traps. The default config must run offline.
- **No real host execution:** Never execute attacker commands on the host OS. Use the in-memory `VirtualFileSystem`, command registry, deterministic mock, optional LLM fallback (8 s cap, global hourly + per-session budget), or an isolated no-network Docker/gVisor sandbox. Captured uploads/downloads are never executed.
- **No unsolicited third-party egress:** Geolocation lookups must be opt-in. `geoip.py` only calls the `https://ipwho.is/<ip>` HTTP fallback when `GEOIP_HTTP_FALLBACK=true` is set (off by default).
- **Independent open-source attribution:** Keep the README notice stating Cowrie-X is an independent clean-room Python honeypot inspired by Cowrie and not affiliated with the upstream Cowrie project.
- **Never commit secrets or runtime data:** `.env`, API keys, `var/`, generated SSH host keys, captured payloads, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/`. `.gitignore` covers these; delete or ignore the empty `.benchmarks/` directory if benchmark tooling is added.

## 3. Verified Status (snapshot)

- **Git:** canonical remote `origin` = `https://github.com/zis3c/Cowrie-X.git` (`main` tracks `origin/main`), currently at **v0.5.5** plus merged Dependabot GitHub Actions bumps (#1–#10) (v0.5.5: CodeQL/security workflows + CLI stats drops password collection; previous releases v0.5.4 docs/website polish, v0.5.3 security hardening + About page, v0.5.2 canonical repo/site migration, v0.5.1 100% coverage, v0.5.0 JSONL rotation/packaging, v0.4.0 website/CI/Docker). History: `e209cfd` v0.1.0, `d77c1b8` v0.2.0, `6ac3988` v0.3.0, `4115387` v0.4.0, then website/CI polish and v0.5.0.
- **CI:** `.github/workflows/ci.yml` runs Python 3.11/3.12/3.13: `ruff check src tests`, `bandit -q -r src/cowriex -lll` (high severity only), `pytest -v --cov=cowriex --cov-report=term-missing --cov-fail-under=95` (strict pytest settings come from `pyproject.toml`). `pyproject.toml` pins `[tool.ruff.lint] select = ["E4", "E7", "E9", "F"]` so CI stays stable across ruff versions. `.github/workflows/release-docker.yml` builds multi-arch GHCR images on `v*` tags (verified on v0.4.0). `.github/workflows/publish.yml` builds sdist/wheel and publishes to PyPI via trusted publishing on manual dispatch; PyPI `cowrie-x 0.5.5` is published. GitHub Actions pins bumped by Dependabot (#1–#10): `actions/checkout@v7`, `actions/setup-python@v7`, `actions/upload-artifact@v7`, `actions/configure-pages@v6`, `actions/deploy-pages@v5`, `actions/dependency-review-action@v5`, `docker/setup-qemu-action@v4`, `docker/setup-buildx-action@v4`, `docker/metadata-action@v6`, `docker/build-push-action@v7`.
- **Local environment:** Windows, Python 3.13.0, ruff 0.17.8, bandit 1.9.4. No Docker CLI locally, so `Dockerfile`, `docker-compose.yml`, and the GHCR release workflow are unverified here.
- **Tests:** 119 tests across `tests/test_cowriex_core.py`, `test_cowriex_modules.py`, `test_cowriex_integration.py`, `test_cowriex_coverage.py`, `test_features_extra.py` (25), `test_commands_coverage.py` (14), `test_runtime_coverage.py` (11), `test_sensor_coverage.py`, and `test_security.py`. **119 passed** locally (`$env:PYTHONPATH="src"; python -m pytest --cov=cowriex --cov-report=term-missing --cov-fail-under=95`, ~31 s). Coverage is **100%** locally (0 missed / 3610 statements).
- **Strict pytest config:** `pyproject.toml` sets `addopts = "-ra --strict-config --strict-markers --timeout=20"`, `xfail_strict = true`, `filterwarnings = ["error"]` (warnings fail tests), plus `[tool.coverage.run] source = ["cowriex"]` / `show_missing = true`. CI command: `pytest -v --cov=cowriex --cov-report=term-missing --cov-fail-under=95`. Dev extra includes `geoip2>=4.8.0`; `tests/fixtures/geolite2-city-test.mmdb` is a real MaxMind-format fixture generated for the GeoIP tests. Tests cover live interactive shell, live HASSH drop mode, keyboard-interactive + public-key auth capture, real LLM HTTP call, budgets/cache/providers, real `.mmdb` lookup, webhook/syslog output, Telnet/HTTP/DNS traps including rate-limit and error paths, all traps through `run_forever`, fingerprint extraction paths, MITRE pattern coverage, anomaly training/recovery, sandbox Docker/gVisor/SDK success/timeout/error, CLI follow/replay/stats, and all command handlers.
- **Works today:** server startup/host-key generation, password + keyboard-interactive auth pacing, public-key SHA256 fingerprint capture, exec-mode E2E smoke through the real command registry, SFTP/SCP upload quarantine, opt-in Telnet/HTTP/DNS traps, JSONL/console/syslog/webhook output, Cowrie-compat event mapping, `watch` / `stats` / `replay --timed` / `--asciinema` / `seed-honeyfs`, persona profiles, risk scorer, anomaly persistence, MITRE/HASSH lookup tables.

## 4. Architecture & File Map

```text
cowrie-x/
├── AGENTS.md                   # This handoff file
├── README.md                   # Public docs (check claims before release; some drift, see §7)
├── LICENSE                     # MIT (year 2026, Cowrie-X contributors)
├── CONTRIBUTING.md             # Placeholder repo URL and <your-username>
├── SECURITY.md                 # Private disclosure via GitHub Security Advisories
├── pyproject.toml              # Python >=3.11; extras: llm, geoip, dev; ruff config
├── Dockerfile                  # Non-root image; installs base deps only (no llm/geoip extras)
├── docker-compose.yml          # SSH :2222, mounts config + ./var
├── .github/workflows/
│   ├── ci.yml                  # Py 3.11-3.13: ruff check, bandit -lll, pytest (95% coverage gate)
│   ├── security.yml            # pip check, pip-audit, PR dependency review
│   └── release-docker.yml      # Multi-arch GHCR push on v* tags (verified v0.4.0)
publish.yml             # PyPI trusted publishing on release published/manual dispatch
├── configs/
│   ├── cowrie-x.yaml           # Default config (SSH :2222, JSONL + TTY, traps disabled)
│   └── profiles/               # ubuntu-cloud.yaml, alpine-container.yaml, iot-router.yaml
├── integrations/
│   ├── wazuh/                  # cowriex_rules.xml + README
│   ├── elk/                    # cowriex-index-template.json
│   └── splunk/                 # props.conf
├── assets/                     # cowrie-x-banner.png, cowrie-x-logo.png, cowrie-x-demo.gif
├── docs/                       # INSTALLATION.md, CONFIGURATION.md, BENCHMARKS.md
├── scripts/                    # benchmark.py, benchmark_vs_cowrie.sh (needs Docker + Cowrie; untested locally)
├── website/                    # Static project site (index.html, styles.css, main.js, assets/) deployed to GitHub Pages
│                               # via .github/workflows/pages.yml -> https://zis3c.github.io/Cowrie-X/
├── src/cowriex/
│   ├── __init__.py             # __version__ = "0.5.5"
│   ├── config.py               # Pydantic settings: honeypot, deception, fingerprinting, llm, anomaly, output, protocols + env overrides
│   ├── server.py               # start_server() / run_forever(); Ed25519 host key; opt-in Telnet/HTTP/DNS traps
│   ├── cli.py                  # run, init-config, replay, stats, watch (live tail), seed-honeyfs, version
│   ├── analytics.py            # summarize_jsonl, format_stats_report, parse_tty_log, export_asciinema_cast, format_live_event_line
│   ├── outputs.py              # EventBus: JSONL, console, UDP syslog, webhook; format cowriex|cowrie
│   ├── scoring.py              # Evidence-based risk scorer (0-100)
│   ├── hassh.py                # 33-signature HASSHDNA, lookup, record_sighting/get_stats, is_synthetic_hassh, hassh_action_applies
│   ├── mitre.py                # 61-entry HOMOGLYPH_MAP, 27 regex patterns, 22 technique definitions
│   ├── anomaly.py              # 16-feature IsolationForest detector + JSON state (counters only)
│   ├── geoip.py                # Optional geoip2 mmdb lookup + ipwho.is HTTP fallback + static fallback
│   ├── vfs.py                  # In-memory Linux VFS; CANARY_PATHS has 2 entries; deep decoys in full mode
│   ├── vfs_agent.py            # VFSAgent: openai-compatible/gemini/litellm, redaction, budgets, deterministic mock, sandbox routing
│   ├── sandbox.py              # Docker / gVisor / DockerSDK / Firecracker stub; env-configured
│   ├── honeyfs_seed.py         # VFS export helper used by `cowrie-x seed-honeyfs` (also runnable as a script)
│   ├── commands/
│   │   ├── base.py             # 189 registry keys (94 unique bare commands); docstring says "55+" (stale)
│   │   └── __init__.py         # Command base class + CommandAdapter (run() executes registry handlers)
│   ├── protocols/              # http_trap.py, dns_trap.py, telnet_trap.py (all disabled by default)
│   └── sensor/
│       ├── ssh.py              # CowrieXSSHServer: auth pacing, HASSH capture/drop, event enrichment
│       ├── session.py          # CowrieXSession: banner, exec, interactive shell, SFTP bridge, download URL events
│       ├── sftp.py             # CowrieXSFTPServer: fake read-only files + SHA256 quarantine of uploads
│       ├── fingerprint.py      # HASSH extraction from AsyncSSH _client_kexinit + host-key helpers
│       ├── downloads.py        # extract_download_urls, detect_download_tool, save_captured_payload
│       ├── limits.py           # ConnectionLimiter: per-IP (30/min) + global cap (max_connections)
│       └── tty.py              # TTYLogger (tty.log/tty.raw, 1 MB cap) + detect_fuzz(data, src_ip)
└── tests/
    ├── test_cowriex_core.py        # 9 unit + live AsyncSSH/SFTP/trap tests
    ├── test_cowriex_coverage.py    # 4 module coverage tests (commands smoke, fingerprint, sandbox, SFTP)
    ├── test_cowriex_modules.py     # 25 tests: VFS, all command aliases, filters, fingerprint, HASSH, MITRE, anomaly, sandbox, VFS agent, CLI
    └── test_cowriex_integration.py # 15 tests: live shell/drop/pubkey/kbdint, LLM HTTP, webhook/syslog, GeoIP, Telnet/HTTP/DNS, run_forever traps
    test_features_extra.py       # 25 tests: rotation, real mmdb, GeoIP HTTP, VFS, HASSH, TTY, limiter, downloads, anomaly, config, analytics, CLI, traps
    test_commands_coverage.py    # 14 tests: command handlers + CommandAdapter edge branches
    test_runtime_coverage.py     # 11 tests: VFS agent, sandbox backends, Telnet full session, honeyfs seeder, HTTP edge cases
    fixtures/geolite2-city-test.mmdb # real MaxMind mmdb fixture for GeoIP tests
```

## 5. Runtime Contracts Worth Knowing

- **Events** use `cowriex.*` IDs; `output.format: cowrie` maps them to `cowrie.*` and adds a `sensor` hostname field. Emitted IDs: `session.connect`, `session.closed`, `login.failed` / `login.success` (all carry `method`; publickey attempts include `key_type` + `key_fingerprint` SHA256; plaintext passwords by design, keep logs private), `client.kex`, `hassh.drop`, `command.input` (may carry `anomaly`), `command.output`, `honeytoken.access`, `session.file_download` (URL + tool only; never fetched), `session.file_upload` (SFTP/SCP SHA256 quarantine), `session.fuzz`, `http.request` (with `user_agent` + `body` up to 1 KB), `dns.query` (with `qtype` + `qtype_name`), and Telnet events carrying `"protocol": "telnet"`.
- **Common event fields:** `eventid`, `session`, `src_ip`, `src_port`, `username`, `hassh`, `client_version`, `risk_score`, `mitre_techniques`, `new_techniques`, `high_risk`, plus `geo` when GeoIP works.
- **Risk scorer (`scoring.py`):** weights 5-30 per technique, each technique counted once per session. `login.failed` adds `T1110`; `login.success` adds `T1021.004` + `T1078`; `honeytoken.access` adds `T1555`. Failed logins >= 5 floor `min(60, 20 + 4n)`; honeytoken floor 75; HASSH high/critical gives +20 once; a single low-stage event caps at 40 unless critical/honeytoken/bruteforce; critical set `{T1098, T1486, T1003, T1496, T1505.003}` forces `high_risk`; alert threshold 70; max 100.
- **Anomaly (`anomaly.py`):** 16 command features; IsolationForest (100 estimators, contamination 0.1, random_state 42); trains at >= 10 commands, retrains every 50; saves counters/feature names every 10 commands; loads counters on start but retrains the model; anomaly score is analysis-only and never drives scoring or blocking.
- **VFS (`vfs.py`):** `for_deception(level, seed_canary_keys)` produces 72 entries in `full` and 56 in `restricted`. `CANARY_PATHS` = `/root/.aws/credentials`, `/root/prod_backup_credentials.txt`; deep decoys (full only) include `/root/.ssh/id_rsa`, `/tmp/.hidden_miner_config`. `/.env` is **not** in the VFS even though the session honeytoken detector checks it. The detector matches path or basename, so any mention of `id_rsa` or `.env` trips `honeytoken.access`. `build_default` probes `/var/lib/cowrie-x/fs.pickle`, `/var/lib/cowriex/fs.pickle`, `/var/lib/cowrie-x/honeyfs` and the packaged `honeyfs`, then falls back to the built-in tree. `honeyfs_seed.py` calls `generate_realistic_files()` (optional Faker) and is exposed via `cowrie-x seed-honeyfs`.
- **VFSAgent (`vfs_agent.py`):** the session tries the local command registry first (`CommandAdapter.run`), then `VFSAgent.run_command`. No API key, `provider: mock`, or `deception_mode: deterministic` returns deterministic mock output. Enforces `global_hourly_limit` (0 = unlimited) and `session_call_limit` (default 12); prompts pass through `redact_secrets` when `prompt_sanitization`; 60 s response cache (256 entries); 100-400 ms latency jitter; routes commands starting `./`, `/tmp/`, `/dev/shm/` or containing `| sh`, `| bash`, `sh -c`, `bash -c`, `wget `, `curl `, `chmod +x` to the sandbox only when `llm.enable_sandbox` is true (gVisor → Docker fallback; sandbox failure falls back to LLM/mock; otherwise LLM/mock directly).
- **SFTP:** uploads capped at 10 MB, saved as `<download_dir>/<sha256>`, read-only fake files (`/etc/hostname`, `/root/notes.txt`, `/root/.aws/credentials`). The bridge uses AsyncSSH internals (`SSHServerStreamSession(None, CowrieXSFTPServer, 3, False)` and `conn._owner`); retest on AsyncSSH upgrades.
- **Telnet/HTTP/DNS traps:** zero-dependency asyncio listeners, all default disabled (`protocols.telnet.port` 2323, `protocols.http.port` 8081, `protocols.dns.port` 5353, `dns.reply_ip` 10.0.0.4). Telnet sends a login/password prompt, accepts any credentials, then runs a line-based shell through the command registry/VFSAgent (same honeytoken checks; events carry `"protocol": "telnet"` and reuse `cowriex.session.*`/`login.*`/`command.*` IDs; limiter uses `honeypot.max_per_ip_per_minute` / `max_connections`). HTTP serves fake `/.env`, `/wp-login.php`, `/admin`, parses headers via `readuntil(\r\n\r\n)` + Content-Length body (1 KB logged), and rate-limits at 120 req/min per IP (429 on excess). DNS parses qname/qtype, answers A queries with `reply_ip`, returns NOERROR with zero answers for other qtypes, logs `qtype`/`qtype_name`, and rate-limits at 200 queries/min per IP. All feed `EventBus` and `RiskScorer`.

## 6. Config & Environment Reference

- **Sections:** `honeypot` (`listen_host`, `ssh_port`, `host_key_path`, `ssh_banner`, `hostname`, `os_version`, `prompt_user`, `prompt_path`, `auth_accept_after`, `banner_delay`, `max_connections`, `max_per_ip_per_minute`, `enable_tty_log`, `tty_log_dir`, `download_dir`, `enable_download_capture`); `deception` (`level`, `seed_canary_keys`, `hassh_action`, `hassh_threshold`); `fingerprinting` (`enable_hassh`, `geoip_db_path`); `llm` (`provider`, `model`, `endpoint`, `api_key`, `fallback_models`, `temperature`, `max_tokens`, `timeout_seconds`, `global_hourly_limit`, `session_call_limit`, `prompt_sanitization`, `deception_mode`, `enable_sandbox`, `response_policy_enabled`, `blocked_command_prefixes`, `llm_safe_fallback_enabled`, `max_output_chars`, `response_template_max_lines`); `anomaly` (`enabled`, `state_path`, `window_size`); `output` (`format`, `jsonl_enabled`, `jsonl_path`, `jsonl_max_bytes=50000000`, `jsonl_backup_count=3`, `console_enabled`, `webhook_url`, `webhook_min_risk`, `syslog_host`, `syslog_port`); `protocols.http` (`enabled=false`, `listen_host`, `port=8081`); `protocols.dns` (`enabled=false`, `listen_host`, `port=5353`, `reply_ip=10.0.0.4`); `protocols.telnet` (`enabled=false`, `listen_host`, `port=2323`).
- **Env overrides:** `COWRIEX_LISTEN_HOST`, `COWRIEX_SSH_PORT`, `COWRIEX_SSH_BANNER`, `COWRIEX_HOSTNAME`, `COWRIEX_AUTH_ACCEPT_AFTER`, `COWRIEX_DECEPTION_LEVEL`, `COWRIEX_HASSH_ACTION`, `COWRIEX_GEOIP_DB`, `COWRIEX_JSONL_PATH`, `COWRIEX_OUTPUT_FORMAT`, `COWRIEX_WEBHOOK_URL`, `COWRIEX_SYSLOG_HOST`, `LLM_PROVIDER`, `LLM_MODEL`, `LLM_ENDPOINT`, `LLM_API_KEY`.
- **Read directly elsewhere:** `LLM_SESSION_ID` (OpenCode `x-opencode-session` header), `GEOIP_HTTP_FALLBACK` (default false; opt-in), `GEOIP_HTTP_CACHE_TTL_SECONDS` (86400), `COWRIEX_SANDBOX_RUNTIME` (gvisor), `COWRIEX_SANDBOX_MEMORY` (128m), `COWRIEX_SANDBOX_CPUS` (0.5), `COWRIEX_SANDBOX_TIMEOUT` (30.0).
- `load_settings` silently falls back to defaults when the YAML path does not exist. `configs/cowrie-x.yaml` and the `cowrie-x init-config` template are now in sync for all main keys; keep updating both when adding settings.

## 7. Fixed / Remaining Issues

Fixed in `6ac3988` (keep covered by tests): command registry execution via `CommandAdapter.run`, `detect_fuzz(raw_bytes, src_ip)`, `limiter.release_nowait`, and `hassh_action_applies(action, threshold, intel)` argument order.

Fixed and pushed through `4115387` (v0.4.0):

- **GeoIP:** `geoip.enrich(ip, db_path="")` accepts the configured `fingerprinting.geoip_db_path` (tried first, then fixed search paths), and the `ipwho.is` HTTP fallback is opt-in (`GEOIP_HTTP_FALLBACK` defaults to false).
- **Synthetic HASSH:** `hassh.is_synthetic_hassh(hash, algorithms)` filters fallback hashes by the algorithm string (`client:` / `unknown-kex`); `_capture_hassh` uses it and calls `hassh_dna.record_sighting(hash, src_ip)`.
- **Sandbox flag:** `llm.enable_sandbox` gates sandbox creation and complex-command routing (default false sends complex commands straight to LLM/mock).
- **Dead code removed:** `fingerprinting.enable_ja4s` and the unused `extract_ja4s` helper are gone.
- **Docs/config sync:** `cowrie-x init-config` template includes download, `output.format`, and `protocols.*` keys; sample JSONL matches real event shape; README comparison table/traps table are accurate.
- **CLI/features:** `cowrie-x seed-honeyfs`, `cowrie-x watch` live tail, SFTP + SCP upload quarantine (SHA256).
- **Telnet trap:** opt-in `protocols.telnet` (port 2323) with login prompt, registry/VFSAgent shell, honeytoken checks, `protocol: "telnet"` events; wired into `run_forever` and tested.
- **Test/CI foundation:** `pytest-cov` dev extra, explicit `[tool.ruff.lint] select = ["E4","E7","E9","F"]` (ruff 0.17 changed defaults and broke an earlier push); coverage gate is now **78%** with strict pytest settings (`--strict-config --strict-markers --timeout=20`, `xfail_strict`, `filterwarnings = ["error"]`).

Shipped in `4f92c9a` (plus `408798c` / `8adc209` from the parallel session):

- **Auth intel:** `CowrieXSSHServer.validate_public_key` logs `key_type` + SHA256 `key_fingerprint` on `cowriex.login.failed`; keyboard-interactive auth is now supported (`kbdint_auth_supported` / `get_kbdint_challenge` / `validate_kbdint_response`) and shares pacing with password auth. All login events carry `method` (`password` | `keyboard-interactive` | `publickey`). Tested live with AsyncSSH client keys and kbdint.
- **HTTP trap:** proper header-then-body request parsing, logs `user_agent` + `body` (1 KB cap), per-IP limiter (120 req/min, HTTP 429 on excess).
- **DNS trap:** parses/logs `qtype` + `qtype_name`, answers only A queries with `reply_ip` (other qtypes get NOERROR/0 answers), per-IP limiter (200 queries/min); DNS trap covered through `run_forever`.
- **Shell command realism:** `head`/`tail`/`wc` (in `commands/base.py`) now accept real file arguments through the VFS (plus `-n`/`-l`/`-w`/`-c` flags, stdin fallback, missing-file errors) instead of failing without stdin.
- **Concurrency fix:** `EventBus` now serializes JSONL appends with an `asyncio.Lock` (strict `-W error` exposed interleaved/partial-line races from concurrent emits).
- **Tests:** 53 total, local coverage **81%** (80.84%); added a smoke test over all 189 registered command aliases, 21 flag/argument samples, stdin filter tests (`grep`/`cut`/`tr`/`sed`/`sort`/`uniq`/`awk`), and MITRE auth/event scorer tests. Two sync tests that called `asyncio.run()` were converted to async tests (they leaked an unclosed Windows Proactor event loop under `filterwarnings = ["error"]`).

Fixed in v0.5.5:
- **CodeQL / GitHub security:** default code scanning configured; 4 initial alerts fixed (CLI stats no longer collects/prints attacker passwords, `publish.yml`/`ci.yml`/`benchmark.yml` declare `permissions: contents: read`). Added `Security Audit` workflow (`pip check`, `pip-audit --local --skip-editable`, PR dependency review), `dependabot.yml` (pip, github-actions, docker); enabled Dependabot alerts/security updates, secret scanning push protection, and private vulnerability reporting.
- **Quality:** PEP 639 license metadata (`license = "MIT"`, `license-files`, setuptools>=77); workflows: `ci.yml`, `security.yml`, `codeql` default setup, `pages.yml`, `publish.yml`, `release-docker.yml`, `benchmark.yml`.
- **GitHub Actions (post-v0.5.5 main):** merged Dependabot bumps #1–#10 for `checkout@v7`, `setup-python@v7`, `upload-artifact@v7`, `configure-pages@v6`, `deploy-pages@v5`, `dependency-review-action@v5`, and Docker actions `setup-qemu-action@v4`, `setup-buildx-action@v4`, `metadata-action@v6`, `build-push-action@v7`; CI and Security Audit runs green on `c168fe5`.

Fixed in v0.5.4:
- **Website polish:** FAQ is a single full-width column; `::selection` uses crimson-bright with light text so selected text is visible on both light and dark sections; fresh v0.5.3 benchmark re-run `#50821508432` notes added to docs/README/site. No Python code changes.

Fixed in v0.5.3:
- **Security hardening:** VFS `from_pickle` uses a restricted unpickler with safe fallback; host-key files are created with `os.open(..., 0o600)` and chmodded on load/create; `ConnectionLimiter` uses an O(1) bounded LRU `OrderedDict` and rejected connections do not allocate per-IP state (`tests/test_security.py`).
- **Dependency audit:** `asyncssh>=2.24.0` in `pyproject.toml` (fixes PYSEC-2026-3808 / PYSEC-2026-4026); local transitive deps refreshed (aiohttp, anyio, certifi, idna, requests, urllib3); `pip-audit` reports no known vulnerabilities in the project dependency graph.
- **Website:** GitHub Pages About page (`website/about.html`), nav/footer links, sitemap entry; repo About metadata set via `gh repo edit`; CI/Pages/Docker workflows green for v0.5.3.

Fixed in v0.5.1:
- **Coverage 100%:** remaining sensor, SFTP, session, SSH, trait handler, VFS, scoring, anomaly, honeyfs and command branches covered by `tests/test_sensor_coverage.py` and small test additions (115 tests total). CI gate raised to 95%.
- **HTTP trap refactor:** `_handle_client` is module-level and directly unit-tested for rate-limit/read/write/close failures.
- **SFTP realpath fix:** `realpath("")`, `"."` and `"/root/."` now resolve to `/root`.

Fixed in v0.5.0:
- **JSONL rotation:** `output.jsonl_max_bytes` (default 50 MB, 0 disables) and `output.jsonl_backup_count` (default 3, 0 keeps none); `EventBus._append_jsonl` rotates under the async write lock.
- **Real MaxMind test:** `tests/fixtures/geolite2-city-test.mmdb` + `geoip2` in dev extra; `test_features_extra.py` verifies US/AU/private lookups and all HTTP fallback branches.
- **Command coverage:** handlers and branches in `commands/base.py` (grep/cut/wc/tr/sed/sort/uniq/awk/exec/head/tail/issue.net) and `commands/__init__.py` are covered; coverage is 96% with a 90% CI gate.
- **VFS/secret fixes:** `build_default` no longer probes `cowriex-main`; `-p <value>` redaction now matches a spaced flag value.
- **Packaging:** author credit is `Cowrie-X contributors`; PyPI metadata (urls, classifiers), `publish.yml` trusted-publishing workflow, `CHANGELOG.md` v0.5.0; `geoip2` added to dev extra. PyPI project `cowrie-x` v0.5.5 is published via trusted publishing from `.github/workflows/publish.yml` (`environment: pypi`; pending publisher configured with Environment name Any, which matches the workflow's `pypi` environment).

Remaining open issues:

1. **SFTP relies on AsyncSSH internals** (`SSHServerStreamSession(None, CowrieXSFTPServer, 3, False)`, `conn._owner`); keep the live SFTP test green on each Python/AsyncSSH matrix entry. SFTP/SCP interactions are covered by live + unit tests at 100% statement coverage.
2. **Local-only Docker:** Docker is unavailable on this Windows machine, so `Dockerfile`/`docker-compose.yml` and benchmark scripts are unverified locally; `docs/BENCHMARKS.md` numbers should be re-checked with Docker before new claims.
3. **honeyfs_seed script default:** `python honeyfs_seed.py` still defaults to `<package>/honeyfs`; the CLI default is `var/lib/cowrie-x/honeyfs`.
4. **Branch coverage not measured:** statement coverage is 100% locally; branch coverage is not enabled/measured yet.

## 8. Development & Verification Commands

```powershell
# Install editable with dev tools
pip install -e ".[dev]"

# Tests (needs PYTHONPATH unless installed editable)
$env:PYTHONPATH="src"; python -m pytest -q

# Tests with the CI coverage gate (plain pytest already applies strict warnings/markers/timeout)
$env:PYTHONPATH="src"; python -m pytest -q --cov=cowriex --cov-report=term-missing --cov-fail-under=95

# Lint / security (console scripts may not be on PATH; python -m works)
python -m ruff check src tests
python -m bandit -q -r src/cowriex -lll

# Run locally (default config path is relative to cwd)
cowrie-x run -c configs/cowrie-x.yaml
python -m cowriex.cli run -c configs/profiles/ubuntu-cloud.yaml

# CLI analytics
cowrie-x stats var/log/cowrie-x/events.jsonl
cowrie-x replay var/log/cowrie-x/tty/<id>/tty.log --timed
cowrie-x replay var/log/cowrie-x/tty/<id>/tty.log --asciinema out.cast
```

## 9. Remaining Roadmap (For Next Agents)

1. **Release / SIEM polish:** validate `integrations/wazuh`, `integrations/elk`, `integrations/splunk` against real logs; verify the multi-arch GHCR image for future tags (v0.4.0/v0.5.0/v0.5.1/v0.5.2 workflows were green; base extras only). PyPI v0.5.5 published; future releases: run `.github/workflows/publish.yml` (trusted publisher configured for `zis3c/Cowrie-X`).
2. **Multi-protocol hardening:** Telnet line-length cap; optional branch-coverage measurement.
3. **LLM provider hardening:** live-verify DeepSeek, Gemini, Groq/Anthropic via the `llm` extra and custom endpoints; keep it API-key only (no bundled local model runtime).
4. **Optional:** measure branch coverage and consider raising the CI gate from 95% to 100% after confirming Linux CI matches local 100% statement coverage.

## 10. Open-Source Release Checklist

- [x] Author credit set to `Cowrie-X contributors` in `pyproject.toml` and `LICENSE`.
- [x] Grep the tree for private project names, institution/student identifiers, personal emails, staging URLs, and report references; none remain outside git history.
- [ ] Confirm `.env`, keys, `var/`, host keys, captured payloads are untracked/ignored; drop the empty `.benchmarks/` dir or ignore it.
- [ ] Make README claims match code (canary counts, CLI commands, config keys, Python version, Docker extras, trap defaults) and validate the SIEM packs under `integrations/` against sample logs.
- [x] Commit/push v0.5.1, run pytest with the 95% coverage gate (115 passed, 100%), ruff, bandit; Docker release workflow green on v0.4.0/v0.5.0.
- [x] GitHub canonical remote (`origin` = `zis3c/Cowrie-X`), CI green on Python 3.11/3.12/3.13, README/CONTRIBUTING/package URLs updated.
- [x] Tagged v0.4.0, v0.5.0 and v0.5.1 on the previous mirror; v0.5.2 released from the canonical repo (multi-arch GHCR release workflow green).
- [x] Configure PyPI trusted publisher and publish v0.5.5 to PyPI via `publish.yml` (https://pypi.org/project/cowrie-x/0.5.5/).

## 11. Notes for Next Agent

- `asyncssh.connect(...)` in tests must pass `config=None` and `gss_host=None` on Windows to avoid user-config/DNS permission issues; `start_server` also passes `gss_host=None` for offline startup.
- `HASSHDNA._KNOWN` has 33 entries. `MITRE_TECHNIQUES` has 22 definitions, but the 27 regex patterns only cover 19 (`T1078`, `T1083`, `T1110` have no pattern; `T1078`/`T1110` are scored from events).
- HASSH fallback surrogates are `client:`/`unknown-kex` algorithm strings; use `is_synthetic_hassh(hash, algos)` (never the MD5 hash alone) to detect them.
- TTY logs are written to `<tty_log_dir>/<session_id>/tty.log` and `tty.raw` with `[<epoch>.<ms>] IN:/OUT:` lines; `replay --timed/--asciinema` parses that format.
- The `cowrie-x` CLI defaults to `-c configs/cowrie-x.yaml` relative to cwd; a missing file silently loads defaults.
- `vfs.build_default` now probes `/var/lib/cowrie-x/fs.pickle`, `/var/lib/cowriex/fs.pickle`, `/var/lib/cowrie-x/honeyfs`, and the packaged `honeyfs`; `cowrie-x seed-honeyfs -o var/lib/cowrie-x/honeyfs` is auto-loaded on restart.
- Keep this repository standalone and clean; never copy private project material or unrelated proprietary code into it.
