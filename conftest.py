import pytest
from edgeconsole.runtime import (
    get_user_account_store,
    get_session_store,
    get_device_config_cache,
    get_audit_log,
    get_tunnel_registry,
    get_certificate_vault,
    get_policy_index,
)


@pytest.fixture(autouse=True)
def _reset_state():
    stores = [
        get_user_account_store(),
        get_session_store(),
        get_device_config_cache(),
        get_audit_log(),
        get_tunnel_registry(),
        get_certificate_vault(),
        get_policy_index(),
    ]
    for s in stores:
        for attr in list(vars(type(s)).keys()):
            v = getattr(type(s), attr, None)
            if isinstance(v, dict):
                setattr(type(s), attr, {})
            elif isinstance(v, list):
                setattr(type(s), attr, [])
        for attr in list(vars(s).keys()):
            v = getattr(s, attr, None)
            if isinstance(v, dict):
                setattr(s, attr, {})
            elif isinstance(v, list):
                setattr(s, attr, [])
    yield


@pytest.fixture
def fresh_user_store():
    from edgeconsole.users import UserAccountStore
    return UserAccountStore()


@pytest.fixture
def fresh_session_store():
    from edgeconsole.sessions import SessionStore
    return SessionStore()


@pytest.fixture
def fresh_device_cache():
    from edgeconsole.devices import DeviceConfigCache
    return DeviceConfigCache()


@pytest.fixture
def fresh_audit_log():
    from edgeconsole.audit import AuditLog
    return AuditLog()


@pytest.fixture
def fresh_tunnel_registry():
    from edgeconsole.net import TunnelRegistry
    return TunnelRegistry()


@pytest.fixture
def fresh_cert_vault():
    from edgeconsole.net import CertificateVault
    return CertificateVault()


@pytest.fixture
def fresh_policy_index():
    from edgeconsole.net import PolicyIndex
    return PolicyIndex()
