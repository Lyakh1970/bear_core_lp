# Whisper Transcriber Service

Audio/video transcription service using OpenAI Whisper with optional translation.

---

## Deployment

| Parameter | Value |
|-----------|-------|
| **Path** | `/opt/whisper-transcriber` |
| **Public URL** | https://scribe.bearcloud.one |
| **Local port** | 7860 |
| **User** | bear |

---

## Stack

- **Python venv** — isolated environment
- **Whisper** — local transcription (medium model)
- **Gradio** — web UI
- **OpenAI API** — translation (GPT-4o-mini)
- **systemd** — process management
- **Caddy** — reverse proxy + HTTPS

---

## Architecture

```text
Internet
   ↓
Cloudflare (DNS + TLS)
   ↓
Caddy (reverse proxy)
   ↓
Gradio app (UI)
   ↓
Whisper (local transcription)
   ↓
OpenAI API (translation)
```

---

## Files

| File | Location |
|------|----------|
| Application | `/opt/whisper-transcriber/app.py` |
| Environment | `/opt/whisper-transcriber/.env` |
| Virtual env | `/opt/whisper-transcriber/venv/` |
| Systemd unit | `/etc/systemd/system/whisper-transcriber.service` |

---

## Systemd Service

```ini
[Unit]
Description=Whisper Transcriber
After=network.target

[Service]
Type=simple
User=bear
WorkingDirectory=/opt/whisper-transcriber
EnvironmentFile=/opt/whisper-transcriber/.env
ExecStart=/opt/whisper-transcriber/venv/bin/python /opt/whisper-transcriber/app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

---

## Management Commands

```bash
# Check status
systemctl status whisper-transcriber

# Restart service
sudo systemctl restart whisper-transcriber

# View logs
journalctl -u whisper-transcriber -f

# Check port
ss -tulpn | grep 7860

# Test locally
curl http://127.0.0.1:7860
```

---

## Environment Variables

File: `/opt/whisper-transcriber/.env`

```
OPENAI_API_KEY=sk-xxxxx
```

**Important:** Never commit real API keys to the repository.

---

## Source Code

See [apps/transcriber/](../apps/transcriber/) for:

- `app.py` — main application
- `requirements.txt` — Python dependencies
- `whisper-transcriber.service` — systemd unit template
- `README.md` — detailed setup instructions
