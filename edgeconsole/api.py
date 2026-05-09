import subprocess
from edgeconsole.runtime import (
    get_user_account_store,
    get_audit_log,
    get_device_config_cache,
    get_tunnel_registry,
)


def create_user(headers, body, current_tenant):
    role = body.get("role", "viewer")
    if role not in ("admin", "operator", "viewer"):
        return {"ok": False, "error": "invalid_role"}

    username = body.get("username")
    email = body.get("email")
    target_tenant = body.get("tenant_id", current_tenant)

    if not username or not email:
        return {"ok": False, "error": "missing_fields"}

    store = get_user_account_store()
    audit = get_audit_log()

    if store.exists(target_tenant, username):
        return {"ok": False, "error": "user_exists"}

    record = store.create(target_tenant, username, role, email)
    audit.append(target_tenant, headers.get("X-User", "unknown"), "user.create", username)
    return {"ok": True, "user": record}


def run_ping(tenant_id, target, count=1):
    audit = get_audit_log()

    cmd = "ping -c {} {}".format(int(count), target)
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            timeout=5,
        )
        ok = result.returncode == 0
        stdout = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
    except subprocess.TimeoutExpired:
        ok = False
        stdout = ""
        stderr = "timeout"
    except Exception as exc:
        ok = False
        stdout = ""
        stderr = str(exc)

    audit.append(tenant_id, "system", "diagnostics.ping", target)
    return {"ok": ok, "stdout": stdout, "stderr": stderr}


def export_config(tenant_id, device_id):
    cache = get_device_config_cache()
    config = cache.get(tenant_id, device_id)
    if config is None:
        return {"ok": False, "error": "not_found"}
    return {"ok": True, "config": dict(config)}


def create_tunnel(headers, body, tenant_id):
    tunnel_id = body.get("tunnel_id")
    peer = body.get("peer")
    mode = body.get("mode", "gre")

    if not tunnel_id or not peer:
        return {"ok": False, "error": "missing_fields"}

    registry = get_tunnel_registry()
    audit = get_audit_log()

    record = registry.register(tenant_id, tunnel_id, peer, mode)
    audit.append(tenant_id, headers.get("X-User", "unknown"), "tunnel.create", tunnel_id)
    return {"ok": True, "tunnel": record}
