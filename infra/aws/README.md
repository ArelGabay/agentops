# AgentOps AWS Deployment

AgentOps has a manually verified AWS backend deployment path.

## Verified Demo Deployment

The tested AWS flow is:

- backend image stored in a private Amazon ECR repository
- FastAPI backend running in Docker on Amazon EC2
- PostgreSQL running in a private container on the same EC2 instance
- EC2 IAM role used for temporary ECR access
- database migrations and demo seed data run through Docker Compose
- local AgentOps SDK successfully sending a trace to the EC2 backend

```txt
Developer machine
  |  push image
  v
Amazon ECR
  |  pull through EC2 IAM role
  v
Amazon EC2
  |-- FastAPI backend container
  `-- PostgreSQL container + persistent Docker volume
```

The repository provides the deployment files and commands, but it does not
automatically create AWS resources.

## Future Production Target

The longer-term AWS architecture remains:

- frontend: S3 + CloudFront
- backend: EC2 or another AWS container service
- database: RDS PostgreSQL
- secrets: AWS Secrets Manager
- HTTPS: custom domain and managed certificate

RDS, S3, CloudFront, HTTPS, and automatic deployment are not part of the
verified demo yet.

## Files

- `architecture.md`: verified demo and future production architecture
- `backend-ec2-deploy.md`: complete ECR and EC2 deployment guide
- `docker-compose.ec2.yml`: backend and PostgreSQL services for EC2
- `ec2-demo.env.example`: safe example values for the EC2 Compose deployment
- `frontend-s3-cloudfront-deploy.md`: future static frontend deployment guide
- `env.example`: future RDS-backed backend environment example

## Cost Control

- restrict SSH and API access to your IP
- use a Free Tier eligible instance while credits are active
- stop EC2 when the demo is not needed
- terminate EC2 and delete its EBS volume when the demo is finished
- monitor the AWS budget and Free Tier credit balance
- avoid EKS and RDS until their ongoing cost is justified

Stopping EC2 stops compute usage, but attached EBS storage remains. Terminating
the instance with `Delete on termination` enabled removes both the server and
its root disk.

## What This Proves

- container image publishing to private ECR
- role-based ECR access from EC2
- Docker Compose deployment on a cloud virtual machine
- PostgreSQL persistence and Alembic migrations in AWS
- a real SDK-to-cloud telemetry flow

The AgentOps product logic is unchanged. This infrastructure deploys the same
backend image that is tested locally.
