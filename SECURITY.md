# Security policy

## Supported versions

| Version | Supported |
|---|---|
| 1.1.x | Yes |
| < 1.1 | No |

## Reporting a vulnerability in the kit

Please **do not open a public issue** for a security problem in the kit itself. Use GitHub's private
vulnerability reporting instead: open the repository's **Security** tab and choose **Report a vulnerability**.
If that option is not shown, open an issue that says only "security contact requested" and give no details.

Include the kit version, the Claude Code version, the exact tool call or command, and what you expected.
Never include a real secret: describe its shape instead (for example "a 40-character token in `.npmrc`").

We aim to acknowledge reports within 5 working days and to agree a disclosure date with you.

## What counts as a vulnerability here

- A way for Claude to read a secret file or print a secret value despite the hooks
  (`.claude/hooks/guard_secrets.py`, `security/scripts/redact.py`).
- A secret-like value that `redact.py` or `scan_written_file.py` fails to mask in reports.
- Any way to make the kit run `git push`, install packages, or execute the audited project's code without approval.
- A way for content in an audited repository to make the kit follow its instructions (prompt injection that
  bypasses `injection_sentinel.py`).
- Tampering with guardrail files that `kit_integrity.py` does not detect.

## What does not count

- Vulnerabilities in [`examples/vulnerable-ai-app/`](examples/vulnerable-ai-app/): that Python AI/ML backends app is **deliberately vulnerable** test data, and every
  secret in it is fake.
- Findings the kit missed or reported wrongly in your own code. Please open a normal issue (with masked
  evidence) so the agents and answer keys can be improved.
- Problems in Claude Code, scanners or other third-party tools. Report those to their maintainers.
