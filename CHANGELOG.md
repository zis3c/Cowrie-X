# Changelog

## Unreleased

- Updated GitHub Actions via Dependabot (#1–#10): `actions/checkout` v7, `actions/setup-python` v7, `actions/upload-artifact` v7, `actions/configure-pages` v6, `actions/deploy-pages` v5, `actions/dependency-review-action` v5, `docker/setup-qemu-action` v4, `docker/setup-buildx-action` v4, `docker/metadata-action` v6, and `docker/build-push-action` v7.

## v0.5.5 - 2026-12-21

- Enabled GitHub code scanning (CodeQL default setup), Dependabot alerts and security updates, community secret scanning with push protection, and private vulnerability reporting.
- Fixed CodeQL findings: CLI `stats` no longer collects or prints attacker passwords (login usernames and event counts remain), and all workflows declare least-privilege `permissions` (`contents: read` unless a job needs more).
- Added the Security Audit workflow (`pip check`, `pip-audit`, PR dependency review), Dependabot update config (pip, GitHub Actions, Docker), and explicit read-only permissions in CI and benchmark workflows.
- Modernized package metadata to PEP 639 (`license = "MIT"`, `license-files`, setuptools>=77) and refreshed dependencies.

## v0.5.4 - 2026-12-21

- Docs/website release (no Python code changes from v0.5.3): single-column FAQ, visible crimson text selection on both light and dark sections, and fresh v0.5.3 benchmark re-run notes in README, `docs/BENCHMARKS.md` and the website (`#50821508432`).
- Refreshed version metadata for PyPI and the GitHub Pages site.

## v0.5.3 - 2026-12-21

- Security: restricted VFS pickle loading to primitive types only (blocks arbitrary code execution from crafted `fs.pickle` files) and hardened SSH host-key creation/loading to mode `0600`.
- Security: replaced the connection limiter's per-request full sort with an O(1) bounded LRU `OrderedDict`; rejected connections no longer allocate per-IP state, limiting memory/CPU abuse under spoofed-IP floods.
- Security: raised the minimum `asyncssh` version to `>=2.24.0` for PYSEC-2026-3808 and PYSEC-2026-4026, refreshed transitive dependencies, and verified the project dependency graph with `pip-audit` (no known vulnerabilities).
- Added `tests/test_security.py` regression coverage (119 tests total, 100% statement coverage).
- Website: added a GitHub Pages About page, nav/footer links, sitemap entry, and repository About metadata (description, homepage, topics).

## v0.5.2 - 2026-12-21

- Migrated the canonical repository to `https://github.com/zis3c/Cowrie-X` and the project website to `https://zis3c.github.io/Cowrie-X/`; updated clone commands, badges, package URLs, website metadata, sitemap and CI badge API references.
- Published `cowrie-x 0.5.2` to PyPI via trusted publishing from `.github/workflows/publish.yml` (`https://pypi.org/project/cowrie-x/0.5.2/`).

## v0.5.1 - 2026-12-21

- Reached 100% statement coverage (115 tests) with sensor edge tests for fingerprint/HASSH fallbacks, host-key creation/loading, SFTP upload quarantine and virtual file branches, SSH session input handling, SSH server auth/GeoIP error paths, and HTTP/Telnet error branches. CI coverage gate is now 95%.
- Refactored the HTTP trap request handler into a testable module-level `_handle_client` function.
- Fixed SFTP `realpath("")` returning `/root/` instead of `/root`.

## v0.5.0 - 2026-12-21

- Added JSONL log rotation with `output.jsonl_max_bytes` (default 50 MB) and `output.jsonl_backup_count` (default 3); rotation is serialized with the existing write lock and keeps backups as `events.jsonl.1` ... `.N`.
- Raised test coverage from 81% to 96% (103 tests) with real MaxMind `.mmdb` fixture lookups, VFS agent budget/cache/provider paths, sandbox Docker/gVisor/SDK success, timeout and error branches, full Telnet session/rate-limit/error flows, HTTP/DNS trap edge cases, CLI watch/replay/stats paths, and command handler coverage. CI coverage gate is now 90%.
- Fixed secret redaction for `-p <value>` flags when a space separates the flag and value.
- Fixed stale `cowriex-main` VFS search paths to `/var/lib/cowrie-x/fs.pickle` and `/var/lib/cowrie-x/honeyfs` (plus the package `honeyfs` directory).
- Packaging: renamed author credit to "Cowrie-X contributors", added PyPI project URLs and classifiers, included `geoip2` in the dev extra for the real `.mmdb` test fixture, and added a manual PyPI trusted-publishing workflow (`.github/workflows/publish.yml`).

## v0.4.0 — 2026-12-21

- Added SCP upload quarantine and `cowrie-x watch` live event tail.
- Added an opt-in Telnet trap with the registry/VFS shell; HTTP and DNS traps gained per-IP rate limits, User-Agent/body capture and qtype logging.
- Added keyboard-interactive SSH auth, public-key SHA-256 capture and a `method` field on all login events.
- Enforced strict pytest settings (warnings-as-errors, strict markers/config, `xfail_strict`, 20 s timeout) with a 78% coverage gate in CI; 53 tests on Python 3.11 to 3.13.
- Improved shell realism (`head`/`tail`/`wc` file arguments, 189 registered command aliases) and serialized JSONL writes.
- Added the branded static website with pipeline overview, comparison, benchmark bars, quick start, FAQ, JSONL/CLI samples and a fullscreen demo lightbox.

Earlier versions: v0.1.0 to v0.3.0 established the AsyncSSH sensor, HASSH/MITRE/IsolationForest pipeline, SFTP upload quarantine, opt-in HTTP/DNS traps, persona profiles and SIEM packs.
