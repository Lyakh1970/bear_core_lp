# Cloudflare Configuration

DNS and proxy settings for bearcloud.one domain.

---

## Domain

```
bearcloud.one
```

**Registrar:** Dynadot  
**DNS Provider:** Cloudflare (NS delegated)

---

## DNS Records

| Type | Name | Value | Proxy |
|------|------|-------|-------|
| A | pinguin | 88.12.44.105 | DNS only (grey) |
| A | cloud | 88.12.44.105 | DNS only (grey) |
| A | scribe | 88.12.44.105 | DNS only (grey) |

**Note:** Using "DNS only" (grey cloud) because Caddy handles TLS termination with Let's Encrypt.

---

## Name Servers

```
kareem.ns.cloudflare.com
zoe.ns.cloudflare.com
```

---

## Proxy Status Options

| Status | Icon | Use Case |
|--------|------|----------|
| **DNS only** | Grey cloud | Direct connection to origin, Caddy handles TLS |
| **Proxied** | Orange cloud | Traffic through Cloudflare, Cloudflare TLS |

Current setup uses **DNS only** for all services.

---

## Adding New Subdomain

1. Go to **Cloudflare → bearcloud.one → DNS → Records**
2. Click **Add record**
3. Fill in:
   - Type: `A`
   - Name: `subdomain` (e.g., `vision`)
   - IPv4: `88.12.44.105`
   - Proxy status: `DNS only`
4. Save
5. Add corresponding block in Caddyfile on bear-core
6. Reload Caddy: `sudo systemctl reload caddy`

---

## Verification

```bash
# Check DNS resolution
dig +short pinguin.bearcloud.one
dig +short cloud.bearcloud.one
dig +short scribe.bearcloud.one

# Expected output
88.12.44.105
```

---

## Related Documentation

- [network.md](network.md) — Network and port forwarding
- [caddy.md](caddy.md) — Reverse proxy configuration
