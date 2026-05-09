import time


class UserAccountStore:
    _accounts = {}
    _by_tenant = {}

    def __init__(self):
        pass

    def create(self, tenant_id, username, role, email):
        key = (tenant_id, username)
        if key in self._accounts:
            raise ValueError("user_exists")
        record = {
            "tenant_id": tenant_id,
            "username": username,
            "role": role,
            "email": email,
            "created_at": time.time(),
        }
        self._accounts[key] = record
        self._by_tenant.setdefault(tenant_id, []).append(username)
        return dict(record)

    def get(self, tenant_id, username):
        rec = self._accounts.get((tenant_id, username))
        return dict(rec) if rec else None

    def list_for_tenant(self, tenant_id):
        return list(self._by_tenant.get(tenant_id, []))

    def exists(self, tenant_id, username):
        return (tenant_id, username) in self._accounts
