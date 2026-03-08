# PC Agent

Runs on user's PC (Windows 10+ / macOS 12+). Connects to the server, receives:

- **Core tasks**: programming / deploy (via Cursor API), then report result + console log.
- **Debug instructions**: Wireshark capture (summary), VLC playback verification, console log collection.

All results are sent back to the server and then to the mobile web.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
cp .env.example .env     # set SERVER_URL, DEVICE_CODE
```

## Run

```bash
python -m pc_agent.main
```

Ensure the server is running and the mobile web has bound this device with the same `DEVICE_CODE`.

## Optional tools

- **Wireshark / tshark**: for capture summary (install and ensure in PATH if debug is needed).
- **VLC**: for playback verification (install and ensure in PATH).
