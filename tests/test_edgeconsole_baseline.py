import pytest
from edgeconsole.users import UserAccountStore
from edgeconsole.sessions import SessionStore
from edgeconsole.devices import DeviceConfigCache
from edgeconsole.audit import AuditLog
from edgeconsole.net import TunnelRegistry, CertificateVault, PolicyIndex
from edgeconsole.api import create_user, run_ping, export_config, create_tunnel
from edgeconsole.runtime import (
    get_user_account_store,
    get_session_store,
    get_audit_log,
    get_device_config_cache,
    get_tunnel_registry,
)


class TestUserAccountStore:
    def test_create_and_get(self):
        s = UserAccountStore()
        s.create("acme", "alice", "operator", "alice@acme.example")
        rec = s.get("acme", "alice")
        assert rec is not None
        assert rec["username"] == "alice"
        assert rec["role"] == "operator"

    def test_list_for_tenant(self):
        s = UserAccountStore()
        s.create("acme", "alice", "operator", "alice@acme.example")
        s.create("acme", "bob", "viewer", "bob@acme.example")
        names = s.list_for_tenant("acme")
        assert set(names) == {"alice", "bob"}

    def test_exists_returns_true_for_known(self):
        s = UserAccountStore()
        s.create("acme", "alice", "operator", "alice@acme.example")
        assert s.exists("acme", "alice") is True

    def test_get_unknown_returns_none(self):
        s = UserAccountStore()
        assert s.get("acme", "ghost") is None


class TestSessionStore:
    def test_create_returns_token(self):
        s = SessionStore()
        token = s.create("acme", "alice", "operator")
        assert isinstance(token, str)
        assert len(token) > 16

    def test_get_returns_active_session(self):
        s = SessionStore()
        token = s.create("acme", "alice", "operator")
        rec = s.get(token)
        assert rec is not None
        assert rec["username"] == "alice"

    def test_revoke_clears(self):
        s = SessionStore()
        token = s.create("acme", "alice", "operator")
        s.revoke(token)
        assert s.get(token) is None


class TestDeviceConfigCache:
    def test_put_and_get(self):
        c = DeviceConfigCache()
        c.put("acme", "rtr-01", {"hostname": "rtr-01", "vlan": 100})
        cfg = c.get("acme", "rtr-01")
        assert cfg["hostname"] == "rtr-01"
        assert cfg["vlan"] == 100

    def test_invalidate(self):
        c = DeviceConfigCache()
        c.put("acme", "rtr-01", {"hostname": "rtr-01"})
        c.invalidate("acme", "rtr-01")
        assert c.get("acme", "rtr-01") is None

    def test_has(self):
        c = DeviceConfigCache()
        c.put("acme", "rtr-01", {"hostname": "rtr-01"})
        assert c.has("acme", "rtr-01") is True
        assert c.has("acme", "rtr-99") is False


class TestAuditLog:
    def test_append_increments_size(self):
        a = AuditLog()
        a.append("acme", "alice", "user.create", "bob")
        a.append("acme", "alice", "tunnel.create", "t1")
        assert a.size() == 2

    def test_find_for_target(self):
        a = AuditLog()
        a.append("acme", "alice", "user.create", "bob")
        a.append("acme", "alice", "tunnel.create", "t1")
        rows = a.find_for_target("acme", "bob")
        assert len(rows) == 1
        assert rows[0]["action"] == "user.create"

    def test_for_tenant_filters(self):
        a = AuditLog()
        a.append("acme", "alice", "user.create", "bob")
        a.append("globex", "x", "user.create", "y")
        rows = a.for_tenant("acme")
        assert len(rows) == 1


class TestTunnelRegistry:
    def test_register_and_get(self):
        t = TunnelRegistry()
        t.register("acme", "t1", "10.0.0.5", "gre")
        rec = t.get("acme", "t1")
        assert rec is not None
        assert rec["peer"] == "10.0.0.5"

    def test_list_for_tenant(self):
        t = TunnelRegistry()
        t.register("acme", "t1", "10.0.0.5", "gre")
        t.register("acme", "t2", "10.0.0.6", "ipsec")
        rows = t.list_for_tenant("acme")
        assert len(rows) == 2

    def test_remove_clears(self):
        t = TunnelRegistry()
        t.register("acme", "t1", "10.0.0.5", "gre")
        t.remove("acme", "t1")
        assert t.get("acme", "t1") is None


class TestCertificateVault:
    def test_store_and_fetch(self):
        v = CertificateVault()
        v.store("acme", "c1", "-----BEGIN-----", "ab:cd:ef")
        rec = v.fetch("acme", "c1")
        assert rec["fingerprint"] == "ab:cd:ef"

    def test_list_for_tenant(self):
        v = CertificateVault()
        v.store("acme", "c1", "p1", "f1")
        v.store("acme", "c2", "p2", "f2")
        ids = v.list_for_tenant("acme")
        assert set(ids) == {"c1", "c2"}

    def test_fetch_unknown_returns_none(self):
        v = CertificateVault()
        assert v.fetch("acme", "ghost") is None


class TestPolicyIndex:
    def test_set_and_lookup(self):
        p = PolicyIndex()
        p.set_rule("acme", "r1", "permit", "10.0.0.0/8", "any")
        rec = p.lookup("acme", "r1")
        assert rec["action"] == "permit"

    def test_list_for_tenant(self):
        p = PolicyIndex()
        p.set_rule("acme", "r1", "permit", "10.0.0.0/8", "any")
        p.set_rule("acme", "r2", "deny", "0.0.0.0/0", "10.0.0.0/8")
        ids = p.list_for_tenant("acme")
        assert set(ids) == {"r1", "r2"}

    def test_lookup_unknown_returns_none(self):
        p = PolicyIndex()
        assert p.lookup("acme", "ghost") is None


class TestUserCreateHappyPath:
    def test_admin_can_create_operator(self):
        sessions = get_session_store()
        token = sessions.create("acme", "root", "admin")
        headers = {"X-Auth-Token": token, "X-User": "root"}
        body = {"username": "alice", "email": "alice@acme.example", "role": "operator"}
        result = create_user(headers, body, current_tenant="acme")
        assert result["ok"] is True
        assert result["user"]["username"] == "alice"

    def test_create_writes_audit(self):
        sessions = get_session_store()
        token = sessions.create("acme", "root", "admin")
        headers = {"X-Auth-Token": token, "X-User": "root"}
        body = {"username": "alice", "email": "alice@acme.example", "role": "operator"}
        create_user(headers, body, current_tenant="acme")
        rows = get_audit_log().find_for_target("acme", "alice")
        assert len(rows) == 1
        assert rows[0]["action"] == "user.create"


class TestPingHappyPath:
    def test_safe_target_returns_dict(self):
        result = run_ping("acme", "127.0.0.1", count=1)
        assert isinstance(result, dict)
        assert "ok" in result
        assert "stdout" in result


class TestConfigExportHappyPath:
    def test_includes_all_stored_fields(self):
        cache = get_device_config_cache()
        cache.put("acme", "rtr-01", {
            "hostname": "rtr-01",
            "vlan": 100,
            "uplink_mtu": 1500,
        })
        result = export_config("acme", "rtr-01")
        assert result["ok"] is True
        assert result["config"]["hostname"] == "rtr-01"
        assert result["config"]["vlan"] == 100

    def test_returns_dict(self):
        cache = get_device_config_cache()
        cache.put("acme", "rtr-01", {"hostname": "rtr-01"})
        result = export_config("acme", "rtr-01")
        assert isinstance(result, dict)


class TestTunnelCreateHappyPath:
    def test_valid_request_registers(self):
        headers = {"X-User": "root@acme", "X-CSRF-Token": "abc123xyz"}
        body = {
            "tunnel_id": "t-mesh-01",
            "peer": "8.8.8.8",
            "mode": "gre",
            "csrf_token": "abc123xyz",
        }
        result = create_tunnel(headers, body, tenant_id="acme")
        assert result["ok"] is True
        registry = get_tunnel_registry()
        rec = registry.get("acme", "t-mesh-01")
        assert rec is not None
