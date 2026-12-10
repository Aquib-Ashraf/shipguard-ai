# ShipGuard AI Deployment

## Architecture

ShipGuard AI uses a multi-stage Docker build containing:

- React production frontend
- FastAPI backend
- Playwright and Chromium
- SQLite persistence
- Gemini integration

The application runs as a non-root container user.

## Start the application

docker compose build
docker compose up -d

Local URL:
http://127.0.0.1:8080

## Public demonstration

A free Cloudflare Quick Tunnel exposes the local
Docker application through HTTPS.

docker run --rm --name shipguard-tunnel \
  cloudflare/cloudflared:latest \
  tunnel --no-autoupdate \
  --url http://host.docker.internal:8080

The generated HTTPS URL is temporary.

## Production safeguards

- Deployment-level HTTP Basic Authentication
- Protected scan and report endpoints
- Restricted website targets
- Restricted browser network requests
- Process-local operation rate limiting
- Server-side Gemini credentials
- Persistent Docker volumes

## Limitations

- The host computer must remain online.
- The public URL changes when the tunnel restarts.
- Quick Tunnels do not provide guaranteed uptime.
- AI provider availability affects new scans.
- AI-generated test coverage is not exhaustive.
- Rate limits reset when the container restarts.

## Stop the application

docker compose down

Do not use docker compose down -v unless you
intend to delete persistent application data.
