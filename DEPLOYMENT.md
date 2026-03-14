# Deployment guide — Railway

This file shows how to deploy the frontend (`app`) and backend (`ecommerce/backend`) to Railway. It prepares Dockerfiles so you can connect the repository to Railway or deploy using the Railway CLI.

Summary
- Frontend: builds the Vite app and serves `dist` through `nginx`.
- Backend: builds Django app, installs pinned `requirements.txt`, runs `gunicorn`.

Options
1. GitHub integration (recommended)
   - Push this repository to GitHub.
   - In Railway, create a new project and select "Deploy from GitHub".
   - Add two services (frontend and backend) and set their build context paths as shown in `railway.toml`.
   - Add required environment variables (see below).

2. Railway CLI + Docker (local deploy)
   - Install Railway CLI: `curl -sSL https://railway.app/install.sh | sh`
   - Login: `railway login`
   - From repo root you can create services and deploy using Dockerfiles:

```bash
# create project
railway init --name marketplace

# create frontend service
railway service create frontend --dockerfile app/Dockerfile --path app

# create backend service
railway service create backend --dockerfile ecommerce/backend/Dockerfile --path ecommerce/backend

# deploy (will use Dockerfile builds)
railway up
```

Environment variables (suggested)
- `DJANGO_SECRET_KEY` (or set `SECRET_KEY` in Railway env) — replace the insecure key in `ecommerce/ecommerce/settings.py`.
- `DATABASE_URL` — if you want Postgres on Railway; if using SQLite nothing is required but SQLite isn't recommended in production.
- `STRIPE_PUBLISHABLE_KEY`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` for payments.
- Any third-party credentials (FedEx, UPS, PayPal, etc.) used by settings.

Notes & checklist
- The backend `requirements.txt` was generated from the repo virtualenv; verify versions and add any missing packages before deploying.
- If you want static files served by Django, consider a cloud storage (S3) or configure nginx and `collectstatic` correctly.
- For production, switch `DEBUG=False` and configure `ALLOWED_HOSTS`.
- Consider adding a `Procfile` or `entrypoint.sh` if you need custom migration/app-start steps. Example start flow for backend:

```bash
python manage.py migrate --noinput
python manage.py collectstatic --noinput
gunicorn ecommerce.wsgi:application --bind 0.0.0.0:$PORT
```

Next steps I can do for you
- Create a `railway` project and push via Railway CLI (requires your Railway login/API key).
- Add GitHub Actions workflow for automatic deploys on push to `main`.
- Switch backend to use Postgres and create a `docker-compose` for local dev.
