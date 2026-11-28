# Security baseline

- Use a managed secrets vault in deployed environments; `.env` is local development only.
- Hash passwords with a modern password hashing scheme; prefer OIDC/OAuth and MFA.
- Use short-lived access tokens and refresh-token rotation.
- Enforce tenant scope in service authorization and PostgreSQL RLS.
- Never log access tokens, mailbox content unnecessarily, broker passwords, API secrets or payment credentials.
- Encrypt sensitive data in transit and at rest.
- Use scoped service identities for MCP servers and integrations.
- Require explicit user approval for sensitive external actions.
- Validate provider webhooks using signatures, timestamps and replay protection.
- Maintain append-only audit events for financial and administrative actions.
- Run dependency, container, SAST, DAST and authorization tests before production.
