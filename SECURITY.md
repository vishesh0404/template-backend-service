# Security boundary

This template is a starting point. It is not a production certification.

## Implemented

- Settings are validated and production startup fails on wildcard CORS, debug logging, or missing OIDC settings.
- Unexpected errors return `internal_error` and omit exception text.
- Request IDs are echoed only when they match a safe token pattern.
- Readiness failures do not include the database URL.
- Audit log fields named `token`, `password`, `secret`, `authorization`, `cookie`, and `database_url` are redacted.
- CORS is disabled until `CORS_ORIGINS` lists explicit origins. Credentials are not allowed on CORS responses.
- The container process runs as a non-root user.
- CI runs Ruff, mypy, pytest, `pip-audit`, Gitleaks, and a Docker build.
- Protected routes reject forged bearer tokens and client-supplied tenant IDs.

## Not implemented

- OIDC signature, issuer, audience, and expiry checks. `TokenValidator.validate` always returns 401.
- Persistent tenant membership storage and permission checks beyond the sample `require_tenant` helper.
- PostgreSQL row-level security policies.
- Rate limiting. Put a gateway or edge limit in front of the service before public exposure, and add an application limit once traffic patterns are known.
- Security response headers beyond `nosniff`, `DENY` framing, `no-referrer`, and `no-store`.
- Backup, restore, and incident-response automation.
- Cloud deployment manifests. The deployment target is undecided.
- Organization-wide GitHub Advanced Security. Private-repository secret scanning may be unavailable on the current GitHub plan; the workflow runs Gitleaks instead.

Do not describe a deployment of this template as authenticated or production-ready until the gaps above are closed in the product repository.
