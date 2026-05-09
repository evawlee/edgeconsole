# edgeconsole

A Python module for managing edge network device configurations across multi-tenant deployments.

## Features

- User account management with role-based access
- Session tracking
- Device configuration cache
- Audit logging
- Tunnel registry (GRE / IPSec)
- Certificate vault
- Policy index for ACL / firewall rules
- Diagnostic ping handler

## Installation

```bash
pip install -e ".[dev]"
```

## Tests

```bash
pytest tests/
```

## Layout

```
edgeconsole/
├── api.py        # Endpoint handlers
├── audit.py      # Audit log
├── devices.py    # Device config cache
├── net.py        # Tunnel registry, certificate vault, policy index
├── runtime.py    # Module-level singleton registry
├── sessions.py   # Session store
└── users.py      # User account store
```
