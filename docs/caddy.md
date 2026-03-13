# Caddy Reverse Proxy

Caddy serves as the single entry point for all public services on Bear Dev Server.

---

## Caddyfile Location

```
/etc/caddy/Caddyfile
```

---

## Active Services

| Domain | Backend | Description |
|--------|---------|-------------|
| pinguin.bearcloud.one | 192.168.1.99:3000 | File sharing (Pingvin Share) |
| cloud.bearcloud.one | 192.168.1.99:30027 | Nextcloud |
| scribe.bearcloud.one | 127.0.0.1:7860 | Whisper Transcriber |

---

## Current Caddyfile

```caddyfile
pinguin.bearcloud.one {
    encode zstd gzip
    reverse_proxy 192.168.1.99:3000

    log {
        output file /var/log/caddy/pinguin-access.log
        format json
    }

    header {
        X-Content-Type-Options nosniff
        X-Frame-Options SAMEORIGIN
        Referrer-Policy strict-origin-when-cross-origin
    }
}

cloud.bearcloud.one {
    encode zstd gzip
    reverse_proxy 192.168.1.99:30027

    log {
        output file /var/log/caddy/cloud-access.log
        format json
    }

    header {
        X-Content-Type-Options nosniff
        X-Frame-Options SAMEORIGIN
        Referrer-Policy strict-origin-when-cross-origin
    }
}

scribe.bearcloud.one {
    encode zstd gzip
    reverse_proxy 127.0.0.1:7860

    log {
        output file /var/log/caddy/scribe-access.log
        format json
    }

    header {
        X-Content-Type-Options nosniff
        X-Frame-Options SAMEORIGIN
        Referrer-Policy strict-origin-when-cross-origin
    }
}
```

---

## Management Commands

```bash
# Validate config
sudo caddy validate --config /etc/caddy/Caddyfile

# Format config
sudo caddy fmt --overwrite /etc/caddy/Caddyfile

# Reload (apply changes)
sudo systemctl reload caddy

# Check status
systemctl status caddy

# View logs
journalctl -u caddy -f
```

---

## Features

- **Automatic HTTPS** — Let's Encrypt certificates
- **HTTP/2 & HTTP/3** — modern protocols
- **Compression** — zstd + gzip
- **Security headers** — X-Content-Type-Options, X-Frame-Options, Referrer-Policy
- **JSON access logs** — `/var/log/caddy/*.log`

---

## Related Documentation

- [caddy-installation.md](caddy-installation.md) — Installation guide
- [caddy-troubleshooting.md](caddy-troubleshooting.md) — Common issues
- [caddy-pinguin-public.md](caddy-pinguin-public.md) — Publishing services
