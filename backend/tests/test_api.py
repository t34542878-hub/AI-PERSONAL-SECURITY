import os
import tempfile
import uuid

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.gettempdir()}/test_aps_{uuid.uuid4().hex}.db"

from fastapi.testclient import TestClient  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)


def _register_and_headers(email: str):
    r = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "full_name": "Test Guardian User",
            "password": "StrongPassword!123",
            "preferred_language": "ta",
        },
    )
    assert r.status_code == 201, r.text
    token = r.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_health_and_system_status():
    r = client.get("/api/v1/system/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    s = client.get("/api/v1/system/status")
    assert s.status_code == 200
    assert "ai_providers" in s.json()


def test_full_user_lifecycle_and_modules():
    email = f"user_{uuid.uuid4().hex[:8]}@example.com"
    headers = _register_and_headers(email)

    # Profile
    me = client.get("/api/v1/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == email

    # Security Scanner (high risk phishing URL)
    scan = client.post(
        "/api/v1/scanner/analyze",
        headers=headers,
        json={
            "scan_type": "url",
            "content": "http://xn--pypal-4ve.xyz/verify?urgent=1 account suspended",
        },
    )
    assert scan.status_code == 200
    assert scan.json()["risk_level"] in ("HIGH", "CRITICAL")
    assert len(scan.json()["evidence"]) >= 2

    # Memory CRUD
    mem = client.post(
        "/api/v1/memory",
        headers=headers,
        json={
            "category": "preference",
            "title": "Preferred language",
            "content": "Always respond in natural Tamil first.",
        },
    )
    assert mem.status_code == 201
    mem_id = mem.json()["id"]
    lst = client.get("/api/v1/memory?q=Tamil", headers=headers)
    assert lst.status_code == 200
    assert len(lst.json()["memories"]) == 1
    assert client.delete(f"/api/v1/memory/{mem_id}", headers=headers).status_code == 200

    # Intent Shield propose -> approve
    prop = client.post(
        "/api/v1/intent-shield/actions",
        headers=headers,
        json={
            "title": "Share project PDF",
            "user_intent": "Upload and share with my team",
            "target_resource": "Google Drive / Team Folder",
            "data_accessed": "project_report.pdf",
            "expected_changes": "Grant read access to team members",
        },
    )
    assert prop.status_code == 201
    aid = prop.json()["id"]
    assert prop.json()["status"] == "pending_approval"
    dec = client.post(
        f"/api/v1/intent-shield/actions/{aid}/decide",
        headers=headers,
        json={"decision": "approve"},
    )
    assert dec.status_code == 200
    assert dec.json()["status"] == "approved"

    # Agents list & run
    agents_res = client.get("/api/v1/agents")
    assert agents_res.status_code == 200
    assert len(agents_res.json()["agents"]) == 12
    run_res = client.post(
        "/api/v1/agents/run",
        headers=headers,
        json={"agent_id": "personal_security", "goal": "Audit recent suspicious URLs"},
    )
    assert run_res.status_code == 201
    assert run_res.json()["lifecycle_stage"] == "REPORT"

    # File upload + dedup detection + delete
    f1 = client.post(
        "/api/v1/files/upload",
        headers=headers,
        files={"file": ("notes.txt", b"AI Personal Security test file", "text/plain")},
    )
    assert f1.status_code == 201
    assert f1.json()["is_duplicate"] is False
    f2 = client.post(
        "/api/v1/files/upload",
        headers=headers,
        files={"file": ("notes_copy.txt", b"AI Personal Security test file", "text/plain")},
    )
    assert f2.status_code == 201
    assert f2.json()["is_duplicate"] is True
    assert client.delete(f"/api/v1/files/{f1.json()['id']}", headers=headers).status_code == 200
    assert client.delete(f"/api/v1/files/{f2.json()['id']}", headers=headers).status_code == 200

    # Automation CRUD
    auto = client.post(
        "/api/v1/automations",
        headers=headers,
        json={
            "name": "Summarize uploaded PDFs",
            "trigger_type": "file_upload",
            "trigger_config": "*.pdf",
            "action_description": "Run Document Intelligence summary",
        },
    )
    assert auto.status_code == 201
    auto_id = auto.json()["id"]
    tog = client.post(f"/api/v1/automations/{auto_id}/toggle", headers=headers)
    assert tog.status_code == 200
    assert tog.json()["is_active"] is False

    # AI Brain honest status when no API key is set
    chat = client.post(
        "/api/v1/ai/chat",
        headers=headers,
        json={"message": "Hello!", "model_id": "gemini-2.5-flash"},
    )
    assert chat.status_code == 200
    assert chat.json()["provider_status"] in ("not_configured", "ok")

    # Logout & verify token revoked
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_api_ecosystem_2_0():
    email = f"api2_{uuid.uuid4().hex[:8]}@example.com"
    headers = _register_and_headers(email)

    # AI models now include Groq and Ollama
    models = client.get("/api/v1/ai/models").json()["models"]
    providers = {m["provider"] for m in models}
    assert {"gemini", "openai", "anthropic", "groq", "ollama"}.issubset(providers)

    # API Management Center list & toggle & test
    prov_res = client.get("/api/v1/api-management/providers", headers=headers)
    assert prov_res.status_code == 200
    assert len(prov_res.json()["providers"]) >= 11

    tog = client.post("/api/v1/api-management/providers/groq/toggle", headers=headers)
    assert tog.status_code == 200
    assert tog.json()["enabled"] is False
    client.post("/api/v1/api-management/providers/groq/toggle", headers=headers)

    tst = client.post("/api/v1/api-management/providers/virustotal/test", headers=headers)
    assert tst.status_code == 200
    assert tst.json()["status"] in ("not_configured", "configured_env", "configured_db")

    # Audit logs recorded
    logs = client.get("/api/v1/api-management/audit-logs", headers=headers)
    assert logs.status_code == 200
    assert len(logs.json()["logs"]) >= 2

    # SSRF guard blocks private/loopback IP lookup
    ip_res = client.post(
        "/api/v1/network-security/ip-reputation",
        headers=headers,
        json={"ip": "127.0.0.1"},
    )
    assert ip_res.status_code == 200
    assert ip_res.json()["allowed"] is False
    assert ip_res.json()["status"] == "blocked_non_public_ip"

    # DNS check endpoint responds cleanly
    dns_res = client.post(
        "/api/v1/network-security/dns-check",
        headers=headers,
        json={"domain": "localhost"},
    )
    assert dns_res.status_code == 200
    assert "domain" in dns_res.json()


def test_five_external_integrations():
    st = client.get("/api/integrations/status")
    assert st.status_code == 200
    providers = st.json()["providers"]
    assert len(providers) == 6
    names = {p["provider"] for p in providers}
    assert names == {"gemini", "openai", "claude", "groq", "virustotal", "safe_browsing"}

    # Each endpoint must honestly report missing key when unconfigured (no fake success)
    for ep, body in [
        ("/api/ai/gemini", {"prompt": "hello"}),
        ("/api/ai/openai", {"prompt": "hello"}),
        ("/api/ai/claude", {"prompt": "hello"}),
        ("/api/ai/groq", {"prompt": "hello"}),
        ("/api/security/virustotal", {"url": "https://example.com"}),
        ("/api/security/safe-browsing", {"url": "https://example.com"}),
    ]:
        r = client.post(ep, json=body)
        assert r.status_code == 200, ep
        assert r.json()["status"] in (
            "API Key Missing",
            "Not configured",
            "Configured",
            "Connected",
            "Authentication Failed",
            "Connection failed",
            "Rate Limited",
            "Service Unavailable",
        )


def test_oauth_endpoints():
    # Providers status endpoint
    p = client.get("/api/v1/auth/oauth/providers")
    assert p.status_code == 200
    assert "google" in p.json() and "github" in p.json()

    # Unconfigured OAuth login must return 503 (never fake success)
    g = client.get("/api/v1/auth/oauth/google/login", follow_redirects=False)
    assert g.status_code in (302, 503)
    gh = client.get("/api/v1/auth/oauth/github/login", follow_redirects=False)
    assert gh.status_code in (302, 503)

    # Invalid CSRF state on callback must redirect with oauth_error=invalid_state
    cb = client.get(
        "/api/v1/auth/oauth/google/callback?code=fake&state=badstate",
        follow_redirects=False,
    )
    assert cb.status_code == 302
    assert "oauth_error=invalid_state" in cb.headers.get("location", "")



