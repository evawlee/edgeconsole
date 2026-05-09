import time


class DeviceConfigCache:
    _configs = {}
    _ttl = 600

    def __init__(self):
        pass

    def put(self, tenant_id, device_id, config):
        key = (tenant_id, device_id)
        self._configs[key] = {"config": dict(config), "ts": time.time()}

    def get(self, tenant_id, device_id):
        key = (tenant_id, device_id)
        entry = self._configs.get(key)
        if entry is None:
            return None
        if time.time() - entry["ts"] > self._ttl:
            del self._configs[key]
            return None
        return dict(entry["config"])

    def has(self, tenant_id, device_id):
        return self.get(tenant_id, device_id) is not None

    def invalidate(self, tenant_id, device_id):
        self._configs.pop((tenant_id, device_id), None)

    def list_devices(self, tenant_id):
        return [d for (t, d) in self._configs.keys() if t == tenant_id]
