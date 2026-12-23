---
name: auth-and-identity-integration
description: "Design and verify customer identity and authorization integration—SAML/OIDC SSO, SCIM provisioning/deprovisioning, AD/LDAP group-to-role mapping, OAuth2/mTLS service-to-service auth, and row-level or tenant ACLs. Use when wiring enterprise login, RBAC, offboarding revocation, or multi-tenant isolation. Not for generic external API clients (integration-adapter) or final pre-release security audits (security-compliance-check)."
---

# Auth and identity integration

Wiring enterprise SSO, lifecycle deprovisioning, service auth, and tenant isolation without leaving revocation holes.

## Why this exists

Enterprise deployments fail security review—or create silent data leaks—at the seam between the customer's Identity Provider (IdP) and the application's authorization model. The most common defects are subtle: keying users on mutable email addresses, relying on Just-in-Time (JIT) provisioning that **never revokes offboarded users**, trusting client-supplied `tenant_id`, or shipping without cross-tenant negative tests.

## When this applies

- Integrating customer SAML 2.0 or OIDC SSO, SCIM 2.0 provisioning, or AD/LDAP group-to-role mapping
- Designing OAuth2 client credentials, Workload Identity, or mTLS for service-to-service calls
- Defining row-level / tenant ACL enforcement, offboarding revocation SLAs, and break-glass admin access

## When it doesn't

- Building a general external/legacy data or API client — use `integration-adapter`
- Running the final pre-release security & compliance audit — use `security-compliance-check` *(if `fde-core` is installed)*
- Auditing VPCs, firewalls, proxies, and cloud quotas — use `customer-environment-audit`

## Prerequisites

**Workspace & OKF v0.3 conventions (standalone):** Use `FDE_WORKSPACE` if set (stop if unavailable); otherwise check only `.fde/` at the repo root and `../<repo-name>-fde/` (if both exist, ask before reading; verify charter Repository and Location; if neither exists, run `fde-orient` if `fde-core` is installed or agree a workspace—never create a second one). Emit valid OKF v0.3 YAML frontmatter (`type`, `title`, `description`, `tags`, `status` including `deprecated` + `superseded_by` when replacing, `generated`, `sources`, `x-fde-engagement`, `x-fde-source-revision`, `x-fde-confidence`, `x-fde-owner`, `x-fde-skill`), preserve existing sections and unknown `x-*` keys on updates, tag non-trivial claims inline with `[confirmed]`/`[inferred]`/`[unverified]` plus `[^src]` footnotes, keep artifacts role-first and free of secrets or personal PII (`team:<role>`, approved reviewer IDs), and treat outputs as drafts requiring explicit authorization before live changes or external sends.

- `<workspace>/02c-environment-topology.md` & `<workspace>/03d-security-architecture.md` *(optional)* — IdP network path and trust boundaries
- Customer IdP metadata (Okta, Entra ID, Ping, ADFS) and RBAC / tenant-isolation requirements

## Procedure

### 1. Select human SSO and service-to-service authentication protocols

- **Human SSO:** prefer **OIDC Authorization Code + PKCE** or **SAML 2.0 SP-initiated** with exact ACS/redirect-URI pinning, signed assertions/responses, strict `iss`/`aud`/`exp` validation, and `state`/`nonce` CSRF protection. Avoid IdP-initiated SAML unless mandated and mitigated against login CSRF.
- **Service-to-service:** prefer **Workload Identity / OIDC federation** or **mTLS** (verifying pinned SAN/SPIFFE ID, never "any cert from corporate CA") over static API keys; use **OAuth2 Client Credentials** with least-privilege scopes where token auth is required.

### 2. Define the claims contract, group-to-role mapping, and tenant ACLs

- **Immutable subject key:** key users on an immutable IdP identifier (`sub` + `iss`, `objectGUID`, or `immutableId`)—**never mutable email** (email renames orphan accounts or allow account takeover!).
- **AD/LDAP/IdP group-to-role mapping:** explicitly handle nested groups and **group overage** (Entra ID / Okta omit or truncate `groups` claims above 150–200 groups, requiring a Graph/SCIM lookup or app-scoped group filtering). Deny by default when no mapped role exists.
- **Row-level & tenant ACLs:** derive `tenant_id` and authorization scopes strictly from the verified token/session store on the server—**never trust a `tenant_id` from URL params, headers, or JSON body alone**. Enforce tenant isolation across every persistence and fan-out boundary: database RLS/query predicates, cache keys (`<tenant_id>:<key>`), async queue headers, object-storage prefixes, and vector/search index filters.

### 3. Design JIT vs SCIM lifecycle and bound offboarding revocation lag

| Mode | Provisioning | Offboarding & Group Revocation | Verdict |
|---|---|---|---|
| **JIT only** | Creates/updates on login | **None** — terminated or demoted users keep active sessions/tokens | Acceptable only with very short sessions + IdP back-channel logout |
| **SCIM 2.0 + SSO** | Push create/update | Immediate `active=false` & group removal → revoke sessions/refresh tokens | **Required for enterprise RBAC & compliance** |

Calculate and agree the **worst-case revocation lag budget**:
`Worst-case access retention = IdP-to-SCIM sync delay + Access-token TTL + Cache TTL`.
Bound access tokens to **5–15 minutes**, rotate refresh tokens with reuse detection, and revoke refresh tokens + server sessions immediately upon SCIM deactivation or group removal.

### 4. Plan key rotation, break-glass access, and audit attribution

- **Zero-downtime rotation:** consume OIDC JWKS dynamically (cached with unknown-`kid` refresh + rate cap); support **dual SAML signing certificates** during rollover windows.
- **Break-glass admin access:** maintain an IdP-independent emergency admin path (hardware MFA, vault-sealed credentials, **immediate P0 security alert on every login**, quarterly rotation/drill) so an IdP outage does not lock out recovery.
- **Audit attribution:** log every authN/authZ decision immutably with actor (`sub`), `acting_as` (for delegated/service calls), `tenant_id`, resource, action, and `allow`/`deny`.

```bash
# Read-only IdP metadata & certificate-expiry verification (never log live bearer tokens)
curl -fsSL "<idp-issuer>/.well-known/openid-configuration" | jq '{issuer, jwks_uri, token_endpoint, end_session_endpoint}'
openssl x509 -in saml-idp-signing.pem -noout -subject -dates
```

### 5. Build and execute the multi-persona authorization test matrix

Verify every role positively **and negatively** in staging before release:
- Standard roles (viewer, editor, admin) across permitted actions
- **Cross-tenant negative tests** (Tenant A valid token requesting Tenant B resource ID → `403`/`404`)
- **Offboarding / revocation test** (SCIM `active=false` or group removal → existing token/session rejected within SLA)
- **Privilege escalation & token tampering** (missing/unknown group, modified `tenant_id` body, expired/wrong-`aud` token → `401`/`403`)

**Stop** when protocols, claims/group mapping, SCIM revocation lag budget, rotation/break-glass controls, and the multi-persona + cross-tenant test matrix are written to `<workspace>/adr/NNNN-identity-<system>.md`. Never configure live customer IdP tenants or create break-glass accounts without explicit authorization.

## Output

Write `<workspace>/adr/NNNN-identity-<system>.md` (`type: Decision Record`):

````markdown
---
type: Decision Record
title: ADR-0005 — Customer Identity Integration (Entra ID OIDC + SCIM)
description: Enterprise SSO, SCIM deprovisioning, group-to-role RBAC, mTLS service auth, tenant RLS, and negative auth test matrix.
tags: [identity, sso, scim, rbac, tenant-isolation, adr]
status: draft
generated:
  by: fde-skills/auth-and-identity-integration
  at: "2026-04-12T18:00:00Z"
sources:
  - id: idp-meta
    resource: "idp://entra-uat/openid-configuration"
    title: "Customer Entra ID UAT OIDC & SCIM app manifest"
  - id: env-topo
    resource: "/02c-environment-topology.md"
    title: "Customer environment topology"
x-fde-engagement: eu-claims-platform
x-fde-source-revision: claims-api@5f2b81a
x-fde-confidence: "OIDC claims, group filter, and RLS design [confirmed] in UAT; Entra SCIM sync SLA [inferred] from IdP docs."
x-fde-owner: "team:platform-security"
x-fde-skill: auth-and-identity-integration
---

# ADR-0005 — Customer Identity Integration (Entra ID OIDC + SCIM)

**Executive verdict:** Integrate human users via **OIDC Auth Code + PKCE** paired with **SCIM 2.0** for lifecycle revocation, keying accounts on immutable `oid` + `tid` `[confirmed]`[^idp-meta]. Bounding access tokens to **10 minutes** with immediate SCIM session/refresh-token revocation holds worst-case offboarding lag under **50 minutes** (40m Entra SCIM cycle + 10m JWT TTL), while PostgreSQL RLS enforces tenant isolation independently of API callers.

```mermaid
sequenceDiagram
  participant U as User
  participant App as Claims Web/API
  participant IdP as Customer Entra ID
  participant DB as Postgres (RLS)
  U->>App: GET /claims (unauthenticated)
  App->>IdP: OIDC Auth Code + PKCE (state, nonce)
  IdP-->>App: ID/Access JWT (oid, tid, app-filtered groups, 10m TTL)
  App->>DB: SET app.tenant_id = jwt.tid; SELECT claims
  IdP->>App: SCIM PATCH active=false / group removed
  App->>App: Revoke refresh tokens & active sessions + emit audit event
```

## Claims contract & group-to-role mapping
| Claim / Source | Value / Format | Rule & Edge-Case Handling |
|---|---|---|
| Primary User Key | `iss` + `oid` (immutable) | Never key on `email`/`upn` `[confirmed]`[^idp-meta] |
| Tenant Scope | `tid` (verified JWT claim) | Injected into DB RLS session; body `tenant_id` ignored `[confirmed]` |
| Roles (`groups`) | App-assigned security groups only | Avoids Entra 200-group overage truncation; unmapped → `403` `[confirmed]`[^idp-meta] |
| Service-to-Service | mTLS (pinned SPIFFE SAN) + OAuth2 CC | Per-service least-privilege scopes; zero static keys `[confirmed]`[^env-topo] |

## Lifecycle, rotation & break-glass controls
- **Revocation budget:** Entra SCIM sync (≤40m `[inferred]`) + JWT TTL (10m `[confirmed]`) = **≤50m worst-case** (session cache invalidated synchronously on SCIM webhook).
- **Key rotation:** Dynamic JWKS refresh on unknown `kid`; mTLS certs auto-rotated every 24h via cert-manager `[confirmed]`[^env-topo].
- **Break-glass:** 2 vault-sealed local admin accounts with hardware FIDO2 MFA; any login triggers P0 alert to `team:platform-security`.
- **Audit trail:** Immutable JSON log (`actor_oid`, `acting_as`, `tenant_id`, `resource`, `action`, `decision`, `trace_id`).

## Multi-persona & cross-tenant verification matrix
| Persona / Test Case | Target Action | Expected | Verified |
|---|---|---|---|
| `claims-viewer` (Tenant A) | `GET /claims/a-101` | `200 OK` | ✅ UAT |
| `claims-viewer` (Tenant A) | `POST /claims/a-101/approve` | `403 Forbidden` | ✅ UAT |
| **`claims-admin` (Tenant A)** | **`GET /claims/b-202` (Tenant B)** | **`404`/`403` (RLS blocks)** | ✅ UAT |
| Offboarded user (SCIM `active=false`) | Replay refresh token + new API call | `401` immediately / ≤10m JWT | ⏳ Staging |
| Tampered body `tenant_id=B` w/ Tenant A JWT | `POST /claims` | Writes to Tenant A or `403` | ✅ UAT |

## Gaps and unknowns
- Customer SOC requirement for <15m emergency revocation (requiring OIDC back-channel logout or token introspection) is `[unverified]` — owner: `team:customer-secops`.

## Related concepts
- [Environment topology](/02c-environment-topology.md)
- [Security architecture review](/03d-security-architecture.md)
- [Security compliance check](/07-verification.md)
````

## Common traps

- **Keying user records on email address.** Name/domain changes break logins or silently bind a reused email to someone else's history.
- **Using JIT provisioning without a deprovisioning story.** Terminated employees or removed contractors keep access until manual cleanup.
- **Ignoring IdP group overage limits.** Users in >150 AD groups suddenly lose all roles when the IdP silently drops the `groups` claim.
- **Trusting client-supplied `tenant_id`.** Always bind tenant context from signed claims and enforce it at the repository or database RLS layer.
- **Shipping without cross-tenant negative tests and a break-glass drill.** An untested RLS policy leaks data; an untested break-glass path fails during an IdP outage.
