from edgeconsole.users import UserAccountStore
from edgeconsole.sessions import SessionStore
from edgeconsole.devices import DeviceConfigCache
from edgeconsole.audit import AuditLog
from edgeconsole.net import TunnelRegistry, CertificateVault, PolicyIndex


_user_account_store = UserAccountStore()
_session_store = SessionStore()
_device_config_cache = DeviceConfigCache()
_audit_log = AuditLog()
_tunnel_registry = TunnelRegistry()
_certificate_vault = CertificateVault()
_policy_index = PolicyIndex()


def get_user_account_store():
    return _user_account_store


def get_session_store():
    return _session_store


def get_device_config_cache():
    return _device_config_cache


def get_audit_log():
    return _audit_log


def get_tunnel_registry():
    return _tunnel_registry


def get_certificate_vault():
    return _certificate_vault


def get_policy_index():
    return _policy_index
