# Claude custom connector

The same Render deployment (Auth0 OAuth, `/mcp`) works as a claude.ai custom connector on web and mobile, alongside ChatGPT. Access tokens are still verified against `canvas:read` only; `offline_access` is advertised so Claude receives a refresh token and the user does not have to reconnect every 15 minutes.

## Auth0

1. Create (or reuse) a Native/public application. Token endpoint authentication method: `None`.
2. Grant types: Authorization Code and Refresh Token. Enable refresh token rotation per your existing policy.
3. Allowed callback URLs: `https://claude.ai/api/mcp/auth_callback` and `https://claude.com/api/mcp/auth_callback`.
4. Authorize the application for the existing Canvas API (the `AUTH0_AUDIENCE` resource) with the `canvas:read` scope.

## Render

Set, then redeploy:

```
AUTH0_ADVERTISED_SCOPES=canvas:read offline_access
```

The value must contain every required scope and may add only `offline_access`; anything else fails closed at startup. When unset, only the required scopes are advertised (ChatGPT behavior is unchanged).

## claude.ai

Settings -> Connectors -> Add custom connector.

- URL: `<public origin>/mcp` (the `MCP_PUBLIC_BASE_URL` origin plus `/mcp`).
- Advanced settings -> OAuth Client ID: the Auth0 application client id. Leave the client secret empty.

Sign in as the single allowed Auth0 subject. Connectors added on claude.ai sync to the Claude mobile apps.

## Notes

- Render Free sleeps when idle; the first request after idle can take about one minute (cold start). Retry once.
- The original-file card (`canvas_fetch_original_for_card`) is only rendered by clients that support it. In Claude the assistant summarizes via `canvas_get_file_content` instead.
