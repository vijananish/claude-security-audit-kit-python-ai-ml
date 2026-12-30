# Changelog

All notable changes to this kit are listed here. The format follows Keep a Changelog, and versions follow
semantic versioning.

## [1.1.0] - 2026-12-22

### Added
- Repository files for publishing: `LICENSE` (MIT), `SECURITY.md`, `CONTRIBUTING.md`, this changelog, and a
  kit CI workflow (`.github/workflows/kit-ci.yml`) that runs the self-test, reference and generator checks and
  an install smoke test.

### Changed
- The GitHub Actions review template moved from `.github/workflows/` to `templates/github-workflows/` so it
  never runs on this repository; `install.sh` still copies it into target repositories. It now uses
  `actions/checkout@v6` and Gitleaks 8.30.1 (`gitleaks git`).
- Security hardening after a review of v1.0: content-aware secret blocking with redacted numbered views,
  fail-closed hooks, prompt-injection sentinel, guardrail integrity lock, redacted audit trail
  (details in the README section "What changed in v1.1.0").

Size: 51 agents · 54 skills · 18 commands.

## [1.0.0]

- First release: Python AI backend security audit kit.
