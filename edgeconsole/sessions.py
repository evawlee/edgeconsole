import secrets
import time


SESSION_TTL = 3600


class SessionStore:
    _sessions = {}

    def __init__(self):
        pass

    def create(self, tenant_id, username, role):
        token = secrets.token_urlsafe(24)
        record = {
            "token": token,
            "tenant_id": tenant_id,
            "username": username,
            "role": role,
            "issued_at": time.time(),
            "expires_at": time.time() + SESSION_TTL,
        }
        self._sessions[token] = record
        return token

    def get(self, token):
        rec = self._sessions.get(token)
        if rec is None:
            return None
        if rec["expires_at"] <= time.time():
            return None
        return dict(rec)

    def revoke(self, token):
        self._sessions.pop(token, None)

    def all_active(self):
        now = time.time()
        return [dict(r) for r in self._sessions.values() if r["expires_at"] > now]
