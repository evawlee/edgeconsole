import time


class TunnelRegistry:
    _tunnels = {}

    def __init__(self):
        pass

    def register(self, tenant_id, tunnel_id, peer, mode):
        key = (tenant_id, tunnel_id)
        record = {
            "tenant_id": tenant_id,
            "tunnel_id": tunnel_id,
            "peer": peer,
            "mode": mode,
            "registered_at": time.time(),
        }
        self._tunnels[key] = record
        return dict(record)

    def get(self, tenant_id, tunnel_id):
        rec = self._tunnels.get((tenant_id, tunnel_id))
        return dict(rec) if rec else None

    def list_for_tenant(self, tenant_id):
        return [dict(v) for (t, _), v in self._tunnels.items() if t == tenant_id]

    def remove(self, tenant_id, tunnel_id):
        self._tunnels.pop((tenant_id, tunnel_id), None)


class CertificateVault:
    _certs = {}

    def __init__(self):
        pass

    def store(self, tenant_id, cert_id, pem, fingerprint):
        key = (tenant_id, cert_id)
        record = {
            "tenant_id": tenant_id,
            "cert_id": cert_id,
            "pem": pem,
            "fingerprint": fingerprint,
            "stored_at": time.time(),
        }
        self._certs[key] = record
        return dict(record)

    def fetch(self, tenant_id, cert_id):
        rec = self._certs.get((tenant_id, cert_id))
        return dict(rec) if rec else None

    def list_for_tenant(self, tenant_id):
        return [v["cert_id"] for (t, _), v in self._certs.items() if t == tenant_id]


class PolicyIndex:
    _rules = {}

    def __init__(self):
        pass

    def set_rule(self, tenant_id, rule_id, action, source, destination):
        key = (tenant_id, rule_id)
        record = {
            "tenant_id": tenant_id,
            "rule_id": rule_id,
            "action": action,
            "source": source,
            "destination": destination,
        }
        self._rules[key] = record
        return dict(record)

    def lookup(self, tenant_id, rule_id):
        rec = self._rules.get((tenant_id, rule_id))
        return dict(rec) if rec else None

    def list_for_tenant(self, tenant_id):
        return [v["rule_id"] for (t, _), v in self._rules.items() if t == tenant_id]
