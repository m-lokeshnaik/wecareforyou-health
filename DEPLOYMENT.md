# Docker + Supabase Deployment

## 1. Create Supabase Database

Create a Supabase project, then copy the Postgres connection string from Supabase.
Use the pooled or direct connection string, and keep it private.

Set it in `backend/.env`:

```env
DATABASE_URL=postgresql://postgres:<password>@<host>:5432/postgres
SECRET_KEY=<your-secret>
JWT_SECRET_KEY=<your-jwt-secret>
CORS_ORIGINS=http://localhost:8080
```

The backend automatically converts `postgres://` and `postgresql://` URLs to the SQLAlchemy `psycopg` driver form.

## 2. Build and Start Containers

From the project root:

```powershell
docker compose up --build
```

Open:

```text
http://localhost:8080
```

The Angular container serves the app and proxies `/api` to the Flask backend container.

## 3. Create Tables and Seed Admin

Run this once after the backend can reach Supabase:

```powershell
docker compose run --rm backend python seed.py
```

Default admin values come from:

```env
SEED_ADMIN_EMAIL=admin@wecareforyou.com
SEED_ADMIN_PASSWORD=Admin@123
```

Change those in `backend/.env` before seeding for production.

## 4. Production Domain

When deploying to a real domain, set:

```env
CORS_ORIGINS=https://your-domain.com
```

Then rebuild/restart the backend container.
