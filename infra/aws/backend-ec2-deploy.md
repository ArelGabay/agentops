# Backend EC2 Deploy

This guide explains how to run the AgentOps backend on an AWS EC2 instance using Docker.

## What Runs Here

The EC2 instance runs:

- FastAPI backend
- Docker
- backend container
- Alembic migrations

The database does not run on EC2 in the AWS setup.

The database should be RDS PostgreSQL.

## Backend Environment File

Create an environment file on the EC2 instance.

Example path:

```txt
/home/ubuntu/agentops.env
```

Example values:

```env
APP_NAME="AgentOps API"
APP_ENV=production
DATABASE_URL=postgresql+psycopg://agentops_user:replace-with-password@replace-with-rds-endpoint:5432/agentops
CORS_ALLOW_ORIGINS=https://replace-with-cloudfront-domain.cloudfront.net
```

Do not commit real secrets.

## Build The Backend Image

From the project root on EC2:

```bash
docker build -t agentops-backend:production ./backend
```

## Run Database Migrations

Run Alembic before starting the app:

```bash
docker run --rm \
  --env-file /home/ubuntu/agentops.env \
  agentops-backend:production \
  alembic upgrade head
```

## Run The Backend Container

```bash
docker run -d \
  --name agentops-backend \
  --env-file /home/ubuntu/agentops.env \
  -p 8000:8000 \
  agentops-backend:production
```

## Health Check

Check the backend:

```bash
curl http://EC2_PUBLIC_IP:8000/health
```

Expected result:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

## EC2 Security Group

For a simple demo setup:

- allow inbound `8000` from your IP or demo frontend users
- allow inbound `22` only from your IP
- allow outbound traffic to RDS

For production later, put the backend behind HTTPS and avoid exposing raw port `8000`.

## RDS Security Group

RDS should allow PostgreSQL traffic only from the EC2 security group.

PostgreSQL port:

```txt
5432
```

## Stop The Backend

```bash
docker stop agentops-backend
docker rm agentops-backend
```

## Cost Reminder

EC2 and RDS can cost money.

Stop or delete them after testing if you do not want ongoing cost.
