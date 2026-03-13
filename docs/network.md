# Network Configuration

Network settings for Bear Dev Server infrastructure.

---

## Server Identity

| Parameter | Value |
|-----------|-------|
| **Hostname** | bear-core-lp |
| **LAN IP** | 192.168.1.199 |
| **Public IP** | 88.12.44.105 |
| **Domain** | bearcloud.one |

---

## Port Forwarding (Router)

| External Port | Internal Destination | Protocol | Service |
|---------------|----------------------|----------|---------|
| 80 | 192.168.1.199:80 | TCP | Caddy (HTTP redirect) |
| 443 | 192.168.1.199:443 | TCP | Caddy (HTTPS) |

---

## Internal Services

| Service | Host | Port | Access |
|---------|------|------|--------|
| **Caddy** | bear-core (192.168.1.199) | 80, 443 | Public via port forward |
| **Whisper Transcriber** | bear-core (127.0.0.1) | 7860 | Via Caddy only |
| **Pingvin Share** | TrueNAS (192.168.1.99) | 3000 | Via Caddy |
| **Nextcloud** | TrueNAS (192.168.1.99) | 30027 | Via Caddy |

---

## Network Topology

```text
Internet
   │
   ▼
[Public IP: 88.12.44.105]
   │
   ▼
[Router / NAT]
   │ port forward 80, 443
   ▼
[bear-core-lp: 192.168.1.199]
   │
   ├── Caddy (reverse proxy)
   │      ├── pinguin.bearcloud.one → 192.168.1.99:3000
   │      ├── cloud.bearcloud.one   → 192.168.1.99:30027
   │      └── scribe.bearcloud.one  → 127.0.0.1:7860
   │
   └── Whisper Transcriber (localhost:7860)
   
   │
   ▼
[TrueNAS: 192.168.1.99]
   ├── Pingvin Share (:3000)
   ├── Nextcloud (:30027)
   └── ZeroTier
```

---

## Firewall Considerations

- Only ports 80 and 443 are exposed to the internet
- All services accessed via reverse proxy (Caddy)
- Internal services not directly accessible from outside
- TrueNAS services accessible only from LAN or via Caddy

---

## IP Reservation (Recommended)

To prevent IP changes breaking the setup:

| Device | IP | Method |
|--------|-----|--------|
| bear-core-lp | 192.168.1.199 | DHCP reservation or static |
| TrueNAS | 192.168.1.99 | Static |

---

## Related Documentation

- [cloudflare.md](cloudflare.md) — DNS configuration
- [caddy.md](caddy.md) — Reverse proxy
- [architecture.md](architecture.md) — System overview
