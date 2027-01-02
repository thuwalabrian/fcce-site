# FC Consulting Engineers website

The public site is a FastAPI + Jinja application. Production hosting is moving to **Cloudflare Pages** (static HTML plus a contact Pages Function). The FastAPI app, Docker image and `render.yaml` remain available as a fallback.

Contact requests on Pages are stored in Cloudflare D1. The FastAPI fallback still stores submissions in PostgreSQL when `DATABASE_URL` is configured, with SQLite retained for local development. SMTP callback notifications are supported on the FastAPI fallback; Pages can optionally notify through Resend.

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

## Cloudflare Pages

The Jinja templates stay the source of truth. `scripts/build_static.py` renders every public route with the FastAPI app into `dist/`:

- slashless pages such as `/about` from `about.html` (Cloudflare Pages redirects `/about.html` to `/about`)
- every service and project detail page
- `404.html`, `sitemap.xml`, `robots.txt`, `_redirects`, and `static/` with the existing content-hashed asset URLs
- canonical URLs, Open Graph tags and the sitemap using `SITE_URL` (default `https://fcce-site.pages.dev`; `FCCE_SITE_URL` remains an alias)
- the public contact email from `CONTACT_EMAIL` (default `info@fcceconsultingmw.com`)

The callback form still posts to `/contact` with no JavaScript required. `functions/contact.js` validates the submission, applies the honeypot and a per-IP rate limit, stores the row in the D1 database bound as `DB`, then redirects to `/contact?sent=1#callback`, `/contact?error=1#callback` or `/contact?rate_limited=1#callback`. Optional email runs only when both `RESEND_API_KEY` and `CONTACT_NOTIFY_TO` are set.

### Build and deploy

1. Install Python dependencies and build the static site:

```bash
python -m pip install -r requirements-dev.txt
python scripts/build_static.py
```

2. Apply the schema in `migrations/0001_contact.sql` to a local D1 database for preview. The remote `fcce-contact` database already has this migration applied.

```bash
npx wrangler d1 migrations apply fcce-contact --local
```

3. Deploy the `dist/` folder (Pages picks up `functions/` automatically):

```bash
npx wrangler pages deploy dist
```

Local preview with the contact Function and a local D1 database:

```bash
python scripts/build_static.py
npx wrangler d1 migrations apply fcce-contact --local
npx wrangler pages dev dist
```

Optional Pages environment variables: `RESEND_API_KEY`, `CONTACT_FROM`, `CONTACT_NOTIFY_TO`, `CANONICAL_HOST`, and `RATE_LIMIT_SECRET`. The form works when the email variables are unset. Launch steps are in `docs/GO_LIVE.md`.

`wrangler.toml` sets `name = "fcce-site"`, `pages_build_output_dir = "dist"`, and the D1 binding `DB` for database `fcce-contact` (`database_id` `4621c002-7d20-4997-96ff-9d4c04e0635b`).

## Remote container validation

Push a branch to run `.github/workflows/container-ci.yml`. GitHub-hosted CI runs tests against PostgreSQL, builds the static Pages output, builds the Docker image, and smoke-tests it. No Docker installation is needed on your computer.
