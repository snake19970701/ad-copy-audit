# ad-copy-audit

A tiny, dependency-free checker that audits marketing copy **before** you
publish it. It was built after a real incident: a synced social post carried
the wrong domain from an official account into three other platforms, and
nobody caught it until a human spotted it hours later.

Instead of eyeballing every post, write your rules once as JSON and run the
checker on every draft, caption and script.

## What it checks

- **Domain allowlist** — every URL/domain in the copy must be on your list
  (subdomains of an allowed domain pass). Catches wrong/lookalike domains.
- **Required terms** — e.g. your site, support handle, disclosure line.
- **Forbidden terms** — retired claims, banned wording, old pricing.
- **Required patterns** — e.g. an invite code in the current format.
- **Forbidden patterns** — e.g. a retired invite code format.
- **Warning terms** — wording a human should review, without failing CI.

## Install

```bash
pip install ad-copy-audit   # or run from a checkout: python -m ad_copy_audit
```

## Usage

```bash
ad-copy-audit --rules examples/rules.json examples/post-good.md examples/post-bad.md
```

```text
[OK  ] examples/post-good.md
[FAIL] examples/post-bad.md
  error: (allowed_domains) domain not in allowlist: example.biz (in example.biz)
  error: (required_terms) missing required term: 'example.com'
  error: (forbidden_terms) forbidden term present: 'guaranteed returns'
  error: (required_patterns) required pattern 'invite_code' not found: /INVITE-[A-Z0-9]{6}/
  error: (forbidden_patterns) forbidden pattern 'retired_code' matched: 'OLD-12345'

1/2 files passed
```

Exit code is `1` when any file fails, so it drops straight into CI or a
pre-publish script. `--json` emits machine-readable results.

## Rules file

```json
{
  "allowed_domains": ["example.com"],
  "required_terms": ["example.com"],
  "forbidden_terms": ["guaranteed returns"],
  "required_patterns": {"invite_code": "INVITE-[A-Z0-9]{6}"},
  "forbidden_patterns": {"retired_code": "OLD-[0-9]+"},
  "warn_terms": ["limited time"]
}
```

All keys are optional. Terms match case-insensitively; patterns are Python
regular expressions.

## Development

```bash
python -m pytest tests/
```

## License

MIT
