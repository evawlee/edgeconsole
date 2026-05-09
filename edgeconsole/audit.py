import time


class AuditLog:
    _entries = []

    def __init__(self):
        pass

    def append(self, tenant_id, actor, action, target):
        entry = {
            "ts": time.time(),
            "tenant_id": tenant_id,
            "actor": actor,
            "action": action,
            "target": target,
        }
        self._entries.append(entry)
        return dict(entry)

    def find_for_target(self, tenant_id, target):
        return [
            dict(e) for e in self._entries
            if e["tenant_id"] == tenant_id and e["target"] == target
        ]

    def size(self):
        return len(self._entries)

    def for_tenant(self, tenant_id):
        return [dict(e) for e in self._entries if e["tenant_id"] == tenant_id]
