from ad_copy_audit.audit import audit_text

RULES = {
    "allowed_domains": ["example.com"],
    "required_terms": ["example.com"],
    "forbidden_terms": ["guaranteed returns"],
    "required_patterns": {"invite": r"INVITE-[A-Z0-9]{6}"},
    "forbidden_patterns": {"old_code": r"OLD-[0-9]+"},
    "warn_terms": ["limited time"],
}

def test_clean_copy_passes():
    r = audit_text("Join at app.example.com with INVITE-ABC123", RULES)
    assert r.ok and not r.findings

def test_wrong_domain_fails():
    r = audit_text("Join at example.biz with INVITE-ABC123, see example.com", RULES)
    assert not r.ok
    assert any("example.biz" in f.message for f in r.findings)

def test_subdomain_allowed():
    r = audit_text("app.example.com INVITE-XYZ999", RULES)
    assert r.ok

def test_forbidden_term_and_old_code():
    r = audit_text("example.com INVITE-ABC123 guaranteed returns OLD-123", RULES)
    rules_hit = {f.rule for f in r.findings}
    assert "forbidden_terms" in rules_hit and "forbidden_patterns" in rules_hit

def test_missing_required():
    r = audit_text("hello world", RULES)
    assert not r.ok and len(r.findings) >= 2

def test_warn_does_not_fail():
    r = audit_text("example.com INVITE-ABC123 limited time", RULES)
    assert r.ok and r.findings[0].severity == "warning"
