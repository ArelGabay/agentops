# Backend ECR And EC2 Deployment

This guide reproduces the verified AgentOps backend demo deployment in AWS
region `il-central-1`.

## Architecture

Amazon ECR stores the backend Docker image. Amazon EC2 pulls that image and
runs it beside PostgreSQL through Docker Compose.

```txt
Local build -> ECR -> EC2 -> FastAPI + PostgreSQL
```

## 1. Publish The Backend Image

Create a private ECR repository named `agentops-backend`, then authenticate
Docker:

```bash
ECR_URI=$(aws ecr describe-repositories \
  --repository-names agentops-backend \
  --region il-central-1 \
  --query "repositories[0].repositoryUri" \
  --output text)

ECR_REGISTRY=${ECR_URI%/*}

aws ecr get-login-password --region il-central-1 \
  | docker login --username AWS --password-stdin "$ECR_REGISTRY"
```

Build for the x86 EC2 architecture and push version `v1`:

```bash
docker buildx build \
  --platform linux/amd64 \
  --load \
  -t agentops-backend:aws \
  ./backend

docker tag agentops-backend:aws "$ECR_URI:v1"
docker push "$ECR_URI:v1"
```

## 2. Prepare EC2

Create an EC2 IAM role named `agentops-ec2-ecr-role` with the AWS managed
policy `AmazonEC2ContainerRegistryReadOnly`.

Launch an Ubuntu 24.04 x86 instance with:

- a Free Tier eligible instance type with enough memory for the demo
- 12 GiB encrypted `gp3` storage
- `Delete on termination` enabled
- the `agentops-ec2-ecr-role` instance profile
- SSH port `22` restricted to your IP
- API port `8000` restricted to your IP
- no public PostgreSQL rule

Install Docker and AWS CLI on EC2:

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 curl unzip
sudo systemctl enable --now docker
sudo usermod -aG docker ubuntu

cd /tmp
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" \
  -o awscliv2.zip
unzip -q awscliv2.zip
sudo ./aws/install
```

Reconnect after adding the `ubuntu` user to the Docker group.

## 3. Transfer Deployment Configuration

From the developer machine:

```bash
ssh -i ~/.ssh/agentops-ec2-key.pem \
  ubuntu@EC2_PUBLIC_IP \
  "mkdir -p /home/ubuntu/agentops"

scp -i ~/.ssh/agentops-ec2-key.pem \
  infra/aws/docker-compose.ec2.yml \
  ubuntu@EC2_PUBLIC_IP:/home/ubuntu/agentops/
```

On EC2, create `/home/ubuntu/agentops/.env.ec2` from
`ec2-demo.env.example`. Replace placeholders with the real ECR image URI and a
generated alphanumeric database password. Restrict the file:

```bash
chmod 600 /home/ubuntu/agentops/.env.ec2
```

Do not commit or print the real environment file.

## 4. Authenticate And Pull From ECR

On EC2:

```bash
ECR_URI=$(aws ecr describe-repositories \
  --repository-names agentops-backend \
  --region il-central-1 \
  --query "repositories[0].repositoryUri" \
  --output text)

ECR_REGISTRY=${ECR_URI%/*}

aws ecr get-login-password --region il-central-1 \
  | docker login --username AWS --password-stdin "$ECR_REGISTRY"

docker pull "$ECR_URI:v1"
```

The EC2 IAM role supplies temporary AWS credentials. No access key is stored
on the server.

## 5. Start PostgreSQL And Migrate

```bash
cd /home/ubuntu/agentops

docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  up -d postgres

docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  run --rm backend \
  alembic upgrade head
```

## 6. Start And Verify The Backend

```bash
docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  up -d backend

docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  ps

curl http://127.0.0.1:8000/health
```

From the allowed developer IP:

```bash
curl http://EC2_PUBLIC_IP:8000/health
```

Expected response:

```json
{"status":"ok","service":"agentops-api","version":"0.1.0"}
```

Optional demo data:

```bash
docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  run --rm backend \
  python -m app.utils.seed_demo_data
```

## Operations And Cleanup

View logs:

```bash
docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  logs --tail=100 backend
```

Stop the containers while keeping data:

```bash
docker compose \
  --env-file .env.ec2 \
  -f docker-compose.ec2.yml \
  stop
```

Stopping EC2 stops compute usage but retains its EBS disk. Terminating EC2
removes the server and, when configured, its root disk. Check AWS Billing,
Free Tier usage, ECR images, EC2 instances, and EBS volumes after cleanup.

This deployment uses plain HTTP on a restricted demo port. Add HTTPS before
making the backend broadly public.
