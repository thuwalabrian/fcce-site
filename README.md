# FC Consulting Engineers website

FastAPI website packaged as a portable container. Contact requests are stored in PostgreSQL when `DATABASE_URL` is configured, with SQLite retained for local development. SMTP callback notifications are supported.

## Local development without Docker

```bash
python -m pip install -r requirements-dev.txt
uvicorn app.main:app --reload
```

Copy `.env.example` to `.env`, then run `uvicorn --env-file .env app.main:app --reload`. Leave `DATABASE_URL` empty for the local SQLite fallback. Docker is not required for local coding.

## Container deployment

On a Docker-capable host, run `docker compose up --build`; PostgreSQL data persists in the `fcce-postgres` volume. Local Compose credentials are for development only. GitHub-hosted CI builds and smoke-tests the image and does not require Docker on the developer machine.

## Production secrets

Configure secrets in the hosting provider; never commit them:

- `DATABASE_URL`: managed PostgreSQL URL.
- `RATE_LIMIT_SECRET`: unique high-entropy secret used to HMAC client IPs for persistent rate limiting.
- `FCCE_SITE_URL`: canonical HTTPS URL without a trailing slash.
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_FROM`, `CONTACT_NOTIFY_TO`: notification relay and destination.
- `SMTP_USERNAME` and `SMTP_PASSWORD`: set together when the relay requires authentication.
- `SMTP_USE_SSL=true`: implicit TLS (typically port 465); port 587 uses STARTTLS.

`render.yaml` declares these settings. Add SMTP values and the final domain in the Render dashboard. Callback requests are saved even when email delivery is unavailable; failures are logged with the submission ID.

## Spam protection

The contact form includes a honeypot and limits each IP to five attempts per 15-minute window using the shared database, so limits apply across app instances. Raw IP addresses are not stored; the limiter stores HMAC hashes and prunes expired records. Set a unique `RATE_LIMIT_SECRET` for each environment.

## PostgreSQL backups

The `PostgreSQL backup` GitHub Actions workflow runs daily and can also be started manually. Add a repository Actions secret named `DATABASE_BACKUP_URL` with the database's direct connection URL (not a transaction pooler). Backups are retained as private workflow artifacts for 30 days. Restrict repository access because backup files contain contact personal information.

Download and extract an artifact to get its timestamped `.dump` file. Restore it with:

```bash
pg_restore --clean --if-exists --no-owner --no-acl --dbname="$DATABASE_URL" fcce-postgres-YYYYMMDDTHHMMSSZ.dump
```

This policy covers backup artifacts only. Set a separate legal retention period for live contact records before production launch.

## Remote container validation

Push a branch to run `.github/workflows/container-ci.yml`. GitHub-hosted CI runs tests against PostgreSQL, builds the Docker image, and smoke-tests it. No Docker installation is needed on your computer.
