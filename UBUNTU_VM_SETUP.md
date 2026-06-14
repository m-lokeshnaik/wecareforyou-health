# WeCareForYou Ubuntu VM Setup

Use this guide after cloning the project on an Ubuntu VM.

## 1. Install Required Software

```bash
sudo apt update
sudo apt install -y git curl ca-certificates
```

Install Docker:

```bash
sudo apt install -y docker.io docker-compose-plugin
sudo systemctl enable --now docker
sudo usermod -aG docker $USER
```

Log out and log back in after adding your user to the `docker` group.

Check Docker:

```bash
docker --version
docker compose version
```

## 2. Clone The Project

```bash
git clone https://gitlab1.rpsconsulting.in/26SUB0721_U12/wecareforyou-health.git
cd wecareforyou-health
```

## 3. Create Backend Environment File

Copy the example file:

```bash
cp backend/.env.example backend/.env
nano backend/.env
```

Update these values:

```env
FLASK_ENV=production
FLASK_DEBUG=0
SECRET_KEY=put-a-long-random-secret-here
JWT_SECRET_KEY=put-another-long-random-secret-here
DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@YOUR_SUPABASE_HOST:5432/postgres
SEED_ADMIN_EMAIL=admin@wecareforyou.com
SEED_ADMIN_PASSWORD=Admin@123
CORS_ORIGINS=http://YOUR_VM_PUBLIC_IP
```

For Supabase, copy the database connection string from:

Supabase Dashboard -> Project Settings -> Database -> Connection string.

If your database password contains special characters like `@`, `#`, or `:`, URL-encode them before putting them in `DATABASE_URL`.

## 4. Import Database Schema To Supabase

Open Supabase SQL Editor and run:

```sql
-- Copy and paste the contents of database/schema.sql here
```

Or use `psql` from the VM:

```bash
sudo apt install -y postgresql-client
psql "postgresql://postgres:YOUR_PASSWORD@YOUR_SUPABASE_HOST:5432/postgres" -f database/schema.sql
```

## 5. Start The App With Docker

Build and run:

```bash
docker compose -f docker-compose.aws.yml up -d --build
```

Check containers:

```bash
docker compose -f docker-compose.aws.yml ps
```

View logs:

```bash
docker compose -f docker-compose.aws.yml logs -f backend
docker compose -f docker-compose.aws.yml logs -f frontend
```

Open the app:

```text
http://YOUR_VM_PUBLIC_IP
```

Make sure your VM or AWS security group allows inbound port `80`.

## 6. Seed Sample Data

Run this after the backend container starts:

```bash
docker compose -f docker-compose.aws.yml exec backend python seed.py
```

Default login from seed:

```text
Admin email: admin@wecareforyou.com
Admin password: Admin@123
```

Sample doctor password:

```text
Doctor@123
```

Sample patient password:

```text
Patient@123
```

## 7. Useful Docker Commands

Stop the app:

```bash
docker compose -f docker-compose.aws.yml down
```

Restart:

```bash
docker compose -f docker-compose.aws.yml restart
```

Rebuild after code changes:

```bash
git pull origin main
docker compose -f docker-compose.aws.yml up -d --build
```

## 8. Optional Manual Run Without Docker

Backend:

```bash
sudo apt install -y python3 python3-venv python3-pip
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python seed.py
gunicorn --bind 0.0.0.0:5000 run:app
```

Frontend:

```bash
curl -fsSL https://deb.nodesource.com/setup_24.x | sudo -E bash -
sudo apt install -y nodejs
cd frontend
npm ci
npm run build
```

For production, prefer Docker because it also serves the Angular app through Nginx.

## 9. Jenkins Setup

Create a Jenkins Pipeline job and use this Git repository:

```text
https://gitlab1.rpsconsulting.in/26SUB0721_U12/wecareforyou-health.git
```

Set script path:

```text
Jenkinsfile
```

The Jenkins agent must have:

```text
python3
node and npm
docker
docker compose
```

Allow Jenkins to use Docker:

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

Then click `Build Now`.

## 10. Troubleshooting

If the frontend is opening but API calls fail, check `frontend/nginx.conf` and backend logs:

```bash
docker compose -f docker-compose.aws.yml logs -f backend
```

If login fails, confirm:

```bash
docker compose -f docker-compose.aws.yml exec backend python seed.py
```

If database connection fails, verify `DATABASE_URL` in `backend/.env` and confirm the Supabase host, password, and port are correct.

