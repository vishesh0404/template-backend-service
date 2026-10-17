# Authentication boundary

Products integrate an identity provider. They do not grow a password database from this template.

## Expected protocol

- Browser applications use OIDC Authorization Code with PKCE.
- APIs accept a bearer access token on `Authorization`.
- The API validates issuer, audience, expiry, and signature, then maps `sub` to a user inside the product database.
- Tenant selection is a separate authorization check. `X-Tenant-ID` is an untrusted hint. `require_tenant` allows it only when that tenant is in the authenticated principal's membership set.
- Missing authentication or tenant context returns 401 or 403. It does not fall back to a default tenant.

## Current code

`app/core/auth.py` defines `Principal`, `TokenValidator`, `require_principal`, and `require_tenant`. The default validator rejects every credential with `authentication_not_configured`.

Production startup (`APP_ENV=production`) requires `IDENTITY_PROVIDER=oidc`, `OIDC_ISSUER`, and `OIDC_AUDIENCE`, and rejects placeholder values. Those settings document the intended provider. They do not verify tokens.

## Provider choice

The identity provider is intentionally undecided. Norden Foods already prefers open-source components. A reasonable candidate is Keycloak, compared with a managed OIDC provider. Do not embed that choice in a product until it is approved.

## Registration point

Replace `TokenValidator` and call `set_token_validator` during application startup. Add tests that:

- reject a missing or invalid token
- reject a token whose subject has no membership in the requested tenant
- allow a member of that tenant
- never authorize a request that only supplies `X-Tenant-ID`
