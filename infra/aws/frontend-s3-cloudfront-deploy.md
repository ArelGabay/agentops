# Frontend S3 And CloudFront Deploy

This guide explains how to deploy the AgentOps frontend to AWS S3 and serve it through CloudFront.

## What Runs Here

The frontend is a React/Vite app.

After build, it becomes static files:

- HTML
- CSS
- JavaScript
- assets

Those files can be hosted by S3.

CloudFront sits in front of S3 and gives the app a public HTTPS URL.

## Backend API URL

The frontend needs the backend API URL when it is built.

Example:

```bash
VITE_API_BASE_URL=http://EC2_PUBLIC_IP:8000 npm run build
```

If the backend later gets a domain, use that instead:

```bash
VITE_API_BASE_URL=https://api.agentops.example.com npm run build
```

## Build The Frontend

From the frontend folder:

```bash
cd frontend
npm ci
VITE_API_BASE_URL=http://EC2_PUBLIC_IP:8000 npm run build
```

The build output is created here:

```txt
frontend/dist
```

## Upload To S3

Create an S3 bucket for the frontend files.

Then upload the `dist` folder contents:

```bash
aws s3 sync dist/ s3://YOUR_FRONTEND_BUCKET_NAME --delete
```

## CloudFront

Create a CloudFront distribution in front of the S3 bucket.

CloudFront gives the frontend an HTTPS URL.

Example:

```txt
https://d123456abcdef.cloudfront.net
```

Use this CloudFront URL in the backend CORS config:

```env
CORS_ALLOW_ORIGINS=https://d123456abcdef.cloudfront.net
```

## Cache Invalidation

After uploading a new frontend build, invalidate CloudFront cache:

```bash
aws cloudfront create-invalidation \
  --distribution-id YOUR_DISTRIBUTION_ID \
  --paths "/*"
```

## Cost Reminder

S3 and CloudFront can cost money, but small demo usage is usually low cost.

Delete unused buckets/distributions if you are done testing.
