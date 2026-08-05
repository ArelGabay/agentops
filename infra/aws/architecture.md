# AWS Architecture

AgentOps can run on AWS with a simple low-cost setup.

## Services

### Frontend: S3 + CloudFront

The React frontend is built into static files.

Those files are uploaded to S3.

CloudFront sits in front of S3 and gives the app a public HTTPS URL.

Example:

```txt
https://d123456abcdef.cloudfront.net
```

### Backend: EC2 + Docker

The FastAPI backend runs inside a Docker container on EC2.

EC2 is just a virtual server.

Docker runs the same backend image that works locally.

The backend exposes the API on port `8000`.

Example:

```txt
http://ec2-public-ip:8000
```

Later this can be improved with:

- HTTPS
- domain name
- load balancer
- ECS
- EKS

### Database: RDS PostgreSQL

PostgreSQL should run on RDS in AWS.

RDS is managed PostgreSQL.

That means AWS handles the database server, storage, backups, and patching better than running Postgres manually on EC2.

The backend connects to RDS using `DATABASE_URL`.

## Traffic Flow

```txt
User Browser
  |
  v
CloudFront
  |
  v
S3 Frontend Files
  |
  v
EC2 Backend API
  |
  v
RDS PostgreSQL
```

## Environment Flow

The frontend needs to know the backend API URL at build time:

```env
VITE_API_BASE_URL=http://ec2-public-ip:8000
```

The backend needs to know the database URL and allowed frontend origin:

```env
DATABASE_URL=postgresql+psycopg://user:password@rds-endpoint:5432/agentops
CORS_ALLOW_ORIGINS=https://cloudfront-domain.cloudfront.net
```

## Security Groups

Minimum security group idea:

- CloudFront/S3: public frontend
- EC2: allow HTTP/API traffic only from the browser for demo
- RDS: allow PostgreSQL traffic only from EC2
- SSH: allow only your own IP

## What Is Not Included Yet

This milestone does not include:

- Terraform
- EKS
- ECS
- automatic CI/CD deployment
- AWS Secrets Manager
- HTTPS setup for backend

Those can come later.
