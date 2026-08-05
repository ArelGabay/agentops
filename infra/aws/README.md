# AgentOps AWS Deployment Foundation

This folder documents a low-cost AWS deployment path for AgentOps.

The current AWS target is intentionally simple:

- frontend: S3 + CloudFront
- backend: EC2 running Docker
- database: RDS PostgreSQL
- secrets/config: EC2 environment file for now

This milestone does not provision AWS resources automatically. It provides a clear manual deployment path for portfolio review and future automation.

## Why Not EKS Yet

AWS EKS is intentionally out of scope for this milestone.

Reasons:

- EKS adds a fixed control-plane cost
- local Kubernetes already proves the app can run as Kubernetes workloads
- EC2 + Docker is cheaper and easier to debug first
- RDS is a better production database target than running Postgres in a pod

## Deployment Shape

```txt
Browser
  |
  v
CloudFront + S3
  |
  v
Frontend static files
  |
  v
Backend API on EC2
  |
  v
RDS PostgreSQL
```

## Files

- `architecture.md`: explains the AWS layout and what each AWS service does
- `backend-ec2-deploy.md`: explains how to run the backend on EC2 with Docker
- `frontend-s3-cloudfront-deploy.md`: explains how to deploy the frontend to S3 + CloudFront
- `env.example`: example backend environment file for AWS

## Cost Control

To keep cost low:

- stop or terminate EC2 when you are done testing
- stop/delete RDS when you are done testing
- avoid EKS for now
- keep S3/CloudFront usage small
- do not commit real secrets

## What This Proves

This project now has a real cloud story:

- Dockerized backend
- Dockerized frontend
- AWS deployment plan
- RDS database target
- local Kubernetes manifests

The app logic stays the same. We are only adding deployment infrastructure.
