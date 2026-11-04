# AWS Architecture

AgentOps currently has a verified AWS demo deployment and a separate future
production target.

## Verified Demo Architecture

```txt
Local AgentOps SDK
  |
  | HTTP telemetry from an allowed IP
  v
EC2 public port 8000
  |
  v
FastAPI backend container
  |
  v
PostgreSQL container + Docker volume
```

The backend image reaches EC2 through this path:

```txt
Local Docker build
  |
  v
Private Amazon ECR repository
  |
  | EC2 IAM role with read-only ECR permission
  v
Docker on EC2
```

### Security Boundaries

- SSH port `22` is restricted to the developer's IP.
- API port `8000` is restricted to the developer's IP for the demo.
- PostgreSQL does not publish port `5432` to the internet.
- EC2 receives temporary AWS permissions through an IAM role.
- The database password exists only in the private EC2 environment file.
- No AWS access keys or deployment secrets are committed.

### Persistence

PostgreSQL uses a named Docker volume on the EC2 root disk. Container restarts
keep the database data. Terminating EC2 deletes the data when its EBS root
volume has `Delete on termination` enabled.

## Future Production Architecture

```txt
User browser
  |
  v
CloudFront + S3 frontend
  |
  v
HTTPS backend endpoint
  |
  v
EC2 or managed AWS container service
  |
  v
RDS PostgreSQL
```

RDS would move the database away from the application server and add managed
backups, patching, and database lifecycle controls. S3 and CloudFront would
host the built React frontend behind HTTPS.

## Environment Flow

The EC2 demo reads:

```env
ECR_IMAGE_URI=000000000000.dkr.ecr.il-central-1.amazonaws.com/agentops-backend:v1
POSTGRES_DB=agentops
POSTGRES_USER=agentops
POSTGRES_PASSWORD=replace-with-a-private-password
CORS_ALLOW_ORIGINS=http://localhost:8080
```

The future frontend build will use:

```env
VITE_API_BASE_URL=https://replace-with-backend-domain
```

## Not Included Yet

- RDS deployment
- S3 and CloudFront deployment verification
- HTTPS and custom domain
- Terraform
- automatic CI/CD deployment to AWS
- AWS Secrets Manager
- ECS or EKS
