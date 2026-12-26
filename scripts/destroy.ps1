
param(
    [Parameter(Mandatory=$true)]
    [string]$Environment,
    [string]$ProjectName = "twin"
)

$ErrorActionPreference = "Stop"

# Validate environment parameter
if ($Environment -notmatch '^(dev|test|prod)$') {
    Write-Host "Error: Invalid environment '$Environment'" -ForegroundColor Red
    Write-Host "Available environments: dev, test, prod" -ForegroundColor Yellow
    exit 1
}

Write-Host "Preparing to destroy $ProjectName-$Environment infrastructure..." -ForegroundColor Yellow

# Navigate to terraform directory
Set-Location (Join-Path (Split-Path $PSScriptRoot -Parent) "terraform")

# Get AWS Account ID
$awsAccountId = aws sts get-caller-identity --query Account --output text
if ($LASTEXITCODE -ne 0) {
    throw "Failed to retrieve AWS account ID"
}

$awsRegion = "ap-south-1"

# Initialize Terraform with the same remote state used by deployment
Write-Host "Initializing Terraform with S3 backend..." -ForegroundColor Yellow

terraform init -input=false -reconfigure `
  -backend-config="bucket=twin-terraform-state-$awsAccountId" `
  -backend-config="key=twin/terraform.tfstate" `
  -backend-config="region=$awsRegion" `
  -backend-config="dynamodb_table=twin-terraform-locks" `
  -backend-config="encrypt=true"

if ($LASTEXITCODE -ne 0) {
    throw "Terraform initialization failed"
}

# Select the same workspace used by deployment
Write-Host "Selecting default workspace..." -ForegroundColor Yellow
terraform workspace select default

if ($LASTEXITCODE -ne 0) {
    throw "Failed to select default workspace"
}

Write-Host "Emptying S3 buckets..." -ForegroundColor Yellow

# Define bucket names
$FrontendBucket = "$ProjectName-$Environment-frontend-$awsAccountId"
$MemoryBucket = "$ProjectName-$Environment-memory-$awsAccountId"

# Empty frontend bucket if it exists
aws s3 ls "s3://$FrontendBucket" 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "  Emptying $FrontendBucket..." -ForegroundColor Gray
    aws s3 rm "s3://$FrontendBucket" --recursive

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to empty frontend bucket"
    }
} else {
    Write-Host "  Frontend bucket not found or already empty" -ForegroundColor Gray
}

# Empty memory bucket if it exists
aws s3 ls "s3://$MemoryBucket" 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "  Emptying $MemoryBucket..." -ForegroundColor Gray
    aws s3 rm "s3://$MemoryBucket" --recursive

    if ($LASTEXITCODE -ne 0) {
        throw "Failed to empty memory bucket"
    }
} else {
    Write-Host "  Memory bucket not found or already empty" -ForegroundColor Gray
}

Write-Host "Running Terraform destroy..." -ForegroundColor Yellow

# Destroy the infrastructure for the selected environment
if ($Environment -eq "prod" -and (Test-Path "prod.tfvars")) {
    terraform destroy -var-file="prod.tfvars" `
                     -var="project_name=$ProjectName" `
                     -var="environment=$Environment" `
                     -auto-approve
} else {
    terraform destroy -var="project_name=$ProjectName" `
                     -var="environment=$Environment" `
                     -auto-approve
}

if ($LASTEXITCODE -ne 0) {
    throw "Terraform destroy failed"
}

Write-Host "Infrastructure for $Environment has been destroyed!" -ForegroundColor Green
