# AWS EC2 + Supabase Deployment

This project deploys cleanly as two Docker containers on AWS EC2:

- `frontend`: Angular build served by nginx on port `80`
- `backend`: Flask/Gunicorn API inside Docker, reached through nginx at `/api`
- Database: Supabase Postgres

## 1. Create Supabase Database

1. Create a Supabase project.
2. Go to **Project Settings > Database > Connection string**.
3. Copy the **Transaction pooler** URI when possible.
4. Replace `[YOUR-PASSWORD]` with your database password.

Your URI should look similar to:

```text
postgresql://postgres.PROJECT_REF:PASSWORD@aws-0-REGION.pooler.supabase.com:6543/postgres
```

## 2. Prepare Backend Environment

On the server, create `backend/.env` from the production example:

```bash
cp backend/.env.production.example backend/.env
nano backend/.env
```

Set:

```env
DATABASE_URL=your-supabase-postgres-url
SECRET_KEY=your-long-random-secret
JWT_SECRET_KEY=your-different-long-random-secret
CORS_ORIGINS=http://YOUR_EC2_PUBLIC_IP
SEED_ADMIN_EMAIL=admin@wecareforyou.com
SEED_ADMIN_PASSWORD=change-this-password
```

For a custom domain, use:

```env
CORS_ORIGINS=https://your-domain.com
```

## 3. Create AWS EC2 Instance

Recommended simple setup:

- AMI: Ubuntu Server 24.04 LTS
- Instance type: `t3.micro` or larger
- Security group inbound rules:
  - SSH `22` from your IP
  - HTTP `80` from `0.0.0.0/0`
  - HTTPS `443` from `0.0.0.0/0` if you add SSL later

Do not open port `5000`; nginx proxies API calls internally.

## 4. Install Docker on EC2

SSH into EC2, then run:

```bash
sudo apt update
sudo apt install -y ca-certificates curl git
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo ${UBUNTU_CODENAME:-$VERSION_CODENAME}) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker $USER
```

Log out and SSH back in so the Docker group permission applies.

## 5. Clone and Run App

```bash
git clone https://gitlab1.rpsconsulting.in/26SUB0721_U12/wecareforyou-health.git
cd wecareforyou-health
cp backend/.env.production.example backend/.env
nano backend/.env
docker compose -f docker-compose.aws.yml up --build -d
```

Open:

```text
http://YOUR_EC2_PUBLIC_IP
```

## 6. Create Tables and Seed Admin

Run once:

```bash
docker compose -f docker-compose.aws.yml run --rm backend python seed.py
```

The app uses SQLAlchemy `db.create_all()` in `seed.py`, so it creates the required tables in Supabase before inserting the admin user.

## 7. Useful Commands

View logs:

```bash
docker compose -f docker-compose.aws.yml logs -f
```

Restart:

```bash
docker compose -f docker-compose.aws.yml restart
```

Deploy latest code:

```bash
git pull
docker compose -f docker-compose.aws.yml up --build -d
```

Stop:

```bash
docker compose -f docker-compose.aws.yml down
```
