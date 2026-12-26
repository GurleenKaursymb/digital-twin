
#!/bin/bash
set -e

ENVIRONMENT="${1:-dev}"
PROJECT_NAME="twin"

echo "Deploying $PROJECT_NAME to $ENVIRONMENT..."

# 1. Build Lambda package
cd "$(dirname "$0")/../backend"
echo "Building Lambda package..."
uv run deploy.py

# 2. Initialize Terraform using the existing remote state
cd ../terraform

terraform init -input=false

echo "Using existing default workspace..."
terraform workspace select default

# 3. Apply Terraform
terraform apply \
  -var="project_name=$PROJECT_NAME" \
  -var="environment=$ENVIRONMENT" \
  -auto-approve

# 4. Get deployment outputs
API_URL=$(terraform output -raw api_gateway_url)
FRONTEND_BUCKET=$(terraform output -raw s3_frontend_bucket)
CLOUDFRONT_URL=$(terraform output -raw cloudfront_url)

# 5. Build and deploy frontend
cd ../frontend

echo "NEXT_PUBLIC_API_URL=$API_URL" > .env.production

npm install
npm run build

aws s3 sync ./out "s3://$FRONTEND_BUCKET/" --delete

# 6. Print deployment summary
echo "Deployment complete!"
echo "CloudFront URL: $CLOUDFRONT_URL"
echo "API Gateway: $API_URL"
echo "Frontend Bucket: $FRONTEND_BUCKET"
