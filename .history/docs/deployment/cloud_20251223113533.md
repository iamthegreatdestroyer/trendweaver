# TrendWeaver Cloud Deployment Guide

Complete guide for deploying TrendWeaver to cloud platforms (AWS, Azure).

## Table of Contents

1. [AWS EC2 Deployment](#aws-ec2-deployment)
2. [Azure App Service Deployment](#azure-app-service-deployment)
3. [Environment Configuration](#environment-configuration)
4. [Scaling Strategies](#scaling-strategies)
5. [Monitoring & Logging](#monitoring--logging)
6. [Cost Optimization](#cost-optimization)
7. [Security Hardening](#security-hardening)

---

## AWS EC2 Deployment

### Architecture Overview

```
┌─────────────────────────────────────────┐
│        AWS Cloud Environment            │
├─────────────────────────────────────────┤
│                                         │
│  ┌───────────────────────────────────┐ │
│  │   VPC (10.0.0.0/16)               │ │
│  │                                   │ │
│  │  ┌─────────────────────────────┐ │ │
│  │  │ Public Subnet 1a            │ │ │
│  │  │ - NAT Gateway               │ │ │
│  │  │ - Internet Gateway          │ │ │
│  │  └─────────────────────────────┘ │ │
│  │           ▼                       │ │
│  │  ┌─────────────────────────────┐ │ │
│  │  │ Private Subnet 1a           │ │ │
│  │  │ ┌─────────────────────────┐ │ │
│  │  │ │ EC2: App Instance       │ │ │
│  │  │ │ (t3.large)              │ │ │
│  │  │ │ - Electron App          │ │ │
│  │  │ │ - Prediction Engine     │ │ │
│  │  │ └─────────────────────────┘ │ │
│  │  │ ┌─────────────────────────┐ │ │
│  │  │ │ RDS: MySQL Database     │ │ │
│  │  │ │ (db.t3.micro)           │ │ │
│  │  │ └─────────────────────────┘ │ │
│  │  │ ┌─────────────────────────┐ │ │
│  │  │ │ EBS: Application Data   │ │ │
│  │  │ │ (gp3, 100GB)            │ │ │
│  │  │ └─────────────────────────┘ │ │
│  │  └─────────────────────────────┘ │ │
│  │                                   │ │
│  │  ┌─────────────────────────────┐ │ │
│  │  │ Application Load Balancer   │ │ │
│  │  │ (Port 443/80)               │ │ │
│  │  └─────────────────────────────┘ │ │
│  │                                   │ │
│  └───────────────────────────────────┘ │
│                                         │
│  CloudWatch → CloudTrail → S3          │
│                                         │
└─────────────────────────────────────────┘
```

### Prerequisites

1. **AWS Account** with appropriate permissions
2. **AWS CLI** configured locally
3. **EC2 Key Pair** for SSH access

### Step 1: Create EC2 Instance

```bash
# Create security group
aws ec2 create-security-group \
  --group-name trendweaver-sg \
  --description "TrendWeaver application security group"

# Add inbound rules
aws ec2 authorize-security-group-ingress \
  --group-name trendweaver-sg \
  --protocol tcp --port 22 --cidr 0.0.0.0/0 \
  --protocol tcp --port 80 --cidr 0.0.0.0/0 \
  --protocol tcp --port 443 --cidr 0.0.0.0/0 \
  --protocol tcp --port 5173 --cidr 0.0.0.0/0 \
  --protocol tcp --port 8000 --cidr 0.0.0.0/0

# Launch EC2 instance (t3.large for app + engine)
aws ec2 run-instances \
  --image-id ami-0c55b159cbfafe1f0 \  # Ubuntu 22.04 LTS in us-east-1
  --instance-type t3.large \
  --key-name trendweaver-key \
  --security-groups trendweaver-sg \
  --block-device-mappings 'DeviceName=/dev/sda1,Ebs={VolumeSize=100,VolumeType=gp3,DeleteOnTermination=true}' \
  --tag-specifications 'ResourceType=instance,Tags=[{Key=Name,Value=trendweaver-app}]'

# Get instance IP
aws ec2 describe-instances \
  --filters "Name=tag:Name,Values=trendweaver-app" \
  --query 'Reservations[0].Instances[0].PublicIpAddress'
```

### Step 2: Connect to Instance

```bash
# SSH into instance
ssh -i trendweaver-key.pem ubuntu@<INSTANCE_IP>

# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install -y \
  curl \
  git \
  build-essential \
  nodejs npm \
  python3.11 python3.11-venv python3.11-dev \
  android-sdk-platform-tools
```

### Step 3: Deploy Application

```bash
# Clone repository
cd /home/ubuntu
git clone https://github.com/your-org/trendweaver.git
cd trendweaver

# Install Node dependencies
npm install
npm run build

# Set up Python environment
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Configure environment variables
cat > .env << EOF
NODE_ENV=production
CLAUDE_API_KEY=${CLAUDE_API_KEY}
REDDIT_CLIENT_ID=${REDDIT_CLIENT_ID}
REDDIT_CLIENT_SECRET=${REDDIT_CLIENT_SECRET}
NEWSAPI_KEY=${NEWSAPI_KEY}
DATABASE_URL=sqlite:///./data/trendweaver.db
LOG_LEVEL=info
EOF

# Initialize database
npm run db:migrate

# Start services with PM2
sudo npm install -g pm2

pm2 start npm --name "trendweaver-app" -- run dev
pm2 start python -- -m src.prediction.main
pm2 save
pm2 startup
```

### Step 4: Set Up RDS Database (Optional)

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier trendweaver-db \
  --db-instance-class db.t3.micro \
  --engine mysql \
  --master-username admin \
  --master-user-password <STRONG_PASSWORD> \
  --allocated-storage 20 \
  --vpc-security-group-ids sg-xxxxxxx

# Get endpoint
aws rds describe-db-instances \
  --db-instance-identifier trendweaver-db \
  --query 'DBInstances[0].Endpoint.Address'
```

Update `.env`:
```bash
DATABASE_URL=mysql://admin:password@trendweaver-db.xxxxx.us-east-1.rds.amazonaws.com:3306/trendweaver
```

### Step 5: Set Up Load Balancer & SSL

```bash
# Create Application Load Balancer
aws elbv2 create-load-balancer \
  --name trendweaver-alb \
  --subnets subnet-xxxxx subnet-yyyyy \
  --security-groups sg-trendweaver \
  --scheme internet-facing

# Create target group
aws elbv2 create-target-group \
  --name trendweaver-targets \
  --protocol HTTP \
  --port 5173 \
  --vpc-id vpc-xxxxx

# Register EC2 instance
aws elbv2 register-targets \
  --target-group-arn arn:aws:elasticloadbalancing:... \
  --targets Id=i-xxxxx

# Request SSL certificate (via AWS Certificate Manager)
aws acm request-certificate \
  --domain-name trendweaver.example.com \
  --validation-method DNS

# Create HTTPS listener
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:... \
  --protocol HTTPS \
  --port 443 \
  --ssl-policy ELBSecurityPolicy-TLS-1-2-2017-01 \
  --certificates CertificateArn=arn:aws:acm:...
```

### Step 6: Monitor with CloudWatch

```bash
# Enable detailed monitoring
aws ec2 monitor-instances --instance-ids i-xxxxx

# Create alarm for CPU
aws cloudwatch put-metric-alarm \
  --alarm-name trendweaver-high-cpu \
  --alarm-description "Alert if CPU > 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/EC2 \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 1 \
  --alarm-actions arn:aws:sns:...

# View logs
aws logs tail /aws/ec2/trendweaver --follow
```

---

## Azure App Service Deployment

### Architecture Overview

```
┌──────────────────────────────────────────┐
│       Microsoft Azure Environment        │
├──────────────────────────────────────────┤
│                                          │
│  ┌──────────────────────────────────┐   │
│  │  Azure App Service (Premium P1V2) │   │
│  │  ┌──────────────────────────────┐│   │
│  │  │ Electron App (Linux)          ││   │
│  │  │ Node.js 18 runtime            ││   │
│  │  │ - Prediction Engine           ││   │
│  │  └──────────────────────────────┘│   │
│  └──────────────────────────────────┘   │
│           ▲                              │
│           │                              │
│  ┌──────────────────────────────────┐   │
│  │  Azure Database for MySQL         │   │
│  │  (Single Server or Flexible)     │   │
│  └──────────────────────────────────┘   │
│           ▲                              │
│           │                              │
│  ┌──────────────────────────────────┐   │
│  │  Azure Storage Account            │   │
│  │  (Blob Storage for builds/assets) │   │
│  └──────────────────────────────────┘   │
│                                          │
│  Application Insights → Log Analytics   │
│                                          │
└──────────────────────────────────────────┘
```

### Prerequisites

1. **Azure Account** with subscription
2. **Azure CLI** installed
3. **Service Principal** for deployments

### Step 1: Create Resource Group

```bash
# Login
az login

# Create resource group
az group create \
  --name trendweaver-rg \
  --location eastus

# Create App Service Plan
az appservice plan create \
  --name trendweaver-plan \
  --resource-group trendweaver-rg \
  --sku P1V2 \
  --is-linux
```

### Step 2: Create Web App

```bash
# Create web app
az webapp create \
  --resource-group trendweaver-rg \
  --plan trendweaver-plan \
  --name trendweaver-app \
  --runtime "node|18-lts"

# Set startup command
az webapp config set \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --startup-file "npm run start"

# Enable managed identity
az webapp identity assign \
  --resource-group trendweaver-rg \
  --name trendweaver-app
```

### Step 3: Configure Application Settings

```bash
# Set environment variables
az webapp config appsettings set \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --settings \
    NODE_ENV=production \
    CLAUDE_API_KEY=<API_KEY> \
    REDDIT_CLIENT_ID=<CLIENT_ID> \
    REDDIT_CLIENT_SECRET=<SECRET> \
    NEWSAPI_KEY=<API_KEY> \
    DATABASE_URL="mysql://user:pass@trendweaver-db.mysql.database.azure.com/trendweaver"
```

### Step 4: Create MySQL Database

```bash
# Create MySQL flexible server
az mysql flexible-server create \
  --name trendweaver-db \
  --resource-group trendweaver-rg \
  --location eastus \
  --admin-user dbadmin \
  --admin-password <STRONG_PASSWORD> \
  --sku-name Standard_B2s \
  --tier Burstable \
  --storage-size 32

# Allow app service access
az mysql flexible-server firewall-rule create \
  --name trendweaver-app-access \
  --resource-group trendweaver-rg \
  --server-name trendweaver-db \
  --start-ip-address 0.0.0.0 \
  --end-ip-address 255.255.255.255
```

### Step 5: Configure Deployment

```bash
# Create deployment slot for staging
az webapp deployment slot create \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --slot staging

# Enable continuous deployment from GitHub
az webapp deployment github-actions add \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --repo your-org/trendweaver \
  --branch main \
  --runtime node \
  --runtime-version 18
```

### Step 6: Configure Custom Domain & SSL

```bash
# Verify domain
az webapp config hostname add \
  --resource-group trendweaver-rg \
  --webapp-name trendweaver-app \
  --hostname trendweaver.example.com

# Add SSL certificate
az webapp config ssl bind \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --certificate-thumbprint <THUMBPRINT> \
  --ssl-type SNI
```

### Step 7: Enable Monitoring

```bash
# Create Application Insights
az monitor app-insights component create \
  --app trendweaver-insights \
  --location eastus \
  --resource-group trendweaver-rg \
  --application-type web

# Connect to app
az webapp config appsettings set \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --settings APPINSIGHTS_INSTRUMENTATIONKEY=<KEY>

# View metrics
az monitor metrics list \
  --resource /subscriptions/.../resourceGroups/trendweaver-rg/providers/Microsoft.Web/sites/trendweaver-app \
  --metric "CpuTime" \
  --interval PT1M
```

---

## Environment Configuration

### AWS Configuration

Create `config/aws.yaml`:

```yaml
# AWS Configuration for TrendWeaver

# EC2 Instance Configuration
ec2:
  instance_type: t3.large
  ami_id: ami-0c55b159cbfafe1f0  # Ubuntu 22.04 LTS
  storage: 100                    # GB
  key_pair: trendweaver-key
  security_group: trendweaver-sg

# RDS Database
rds:
  db_instance_class: db.t3.micro
  engine: mysql
  allocated_storage: 20
  backup_retention: 7             # days

# Load Balancer
alb:
  scheme: internet-facing
  ports:
    - 80
    - 443

# CloudWatch
monitoring:
  detailed: true
  metrics_interval: 300            # seconds
  log_retention: 7                 # days
```

### Azure Configuration

Create `config/azure.yaml`:

```yaml
# Azure Configuration for TrendWeaver

# App Service
app_service:
  sku: P1V2
  runtime: node
  runtime_version: 18-lts
  always_on: true
  
# Database
database:
  type: mysql
  tier: Burstable
  sku: Standard_B2s
  storage: 32                      # GB
  auto_grow: true
  
# Storage
storage:
  type: Premium
  access_tier: Hot
  
# Monitoring
monitoring:
  app_insights: true
  log_analytics: true
  retention_days: 30
```

---

## Scaling Strategies

### Horizontal Scaling (AWS)

```bash
# Create Auto Scaling Group
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name trendweaver-asg \
  --launch-template LaunchTemplateName=trendweaver,Version='$Latest' \
  --min-size 2 \
  --max-size 10 \
  --desired-capacity 3 \
  --load-balancer-names trendweaver-alb \
  --health-check-type ELB

# Scale up policy
aws autoscaling put-scaling-policy \
  --auto-scaling-group-name trendweaver-asg \
  --policy-name scale-up \
  --policy-type TargetTrackingScaling \
  --target-tracking-configuration \
    TargetValue=70.0,PredefinedMetricSpecification='{PredefinedMetricType=ASGAverageCPUUtilization}'
```

### Vertical Scaling (Azure)

```bash
# Scale up App Service Plan
az appservice plan update \
  --resource-group trendweaver-rg \
  --name trendweaver-plan \
  --sku P2V2

# Auto-scale based on CPU
az monitor autoscale create \
  --resource-group trendweaver-rg \
  --resource-name-prefix trendweaver \
  --resource-type "Microsoft.Web/serverFarms" \
  --min-count 2 \
  --max-count 10 \
  --count 3
```

---

## Monitoring & Logging

### AWS CloudWatch

```bash
# View application logs
aws logs tail /aws/ec2/trendweaver-app --follow

# Create custom metric
aws cloudwatch put-metric-data \
  --namespace TrendWeaver \
  --metric-name TrendsProcessed \
  --value 100

# Create dashboard
aws cloudwatch put-dashboard \
  --dashboard-name trendweaver-dashboard \
  --dashboard-body file://dashboard.json
```

### Azure Application Insights

```bash
# View performance metrics
az monitor app-insights metric show \
  --app trendweaver-insights \
  --metric pageViews

# Query logs
az monitor log-analytics query \
  --workspace trendweaver-logs \
  --analytics-query "customMetrics | where name == 'TrendsProcessed'"

# Setup alerts
az monitor metrics alert create \
  --name high-error-rate \
  --resource-group trendweaver-rg \
  --scopes /subscriptions/.../... \
  --condition "total (failed requests > 10)"
```

---

## Cost Optimization

### AWS Cost Reduction

```bash
# Use Reserved Instances (40% savings)
aws ec2 purchase-reserved-instances-offering \
  --reserved-instances-offering-id xxxxx \
  --instance-count 1

# Use Spot Instances for non-critical workloads
aws ec2 run-instances \
  --instance-market-options "MarketType=spot,SpotOptions={MaxPrice=0.05}"

# Enable S3 Intelligent-Tiering
aws s3api put-bucket-intelligent-tiering-configuration \
  --bucket trendweaver-builds \
  --id auto-tiering \
  --intelligent-tiering-configuration file://tiering.json
```

### Azure Cost Reduction

```bash
# Use Reserved Instances
az reservations purchase \
  --subscription 123456 \
  --billing-scope subscriptions/123456 \
  --term P1Y \
  --product-name "Virtual Machines Windows Server"

# Enable Azure Hybrid Benefit
az vm update \
  --resource-group trendweaver-rg \
  --name trendweaver-app \
  --license-type Windows_Server
```

---

## Security Hardening

### AWS Security

```bash
# Enable encryption at rest
aws ec2 modify-instance-attribute \
  --instance-id i-xxxxx \
  --ebs-optimized

# Enable VPC Flow Logs
aws ec2 create-flow-logs \
  --resource-type VPC \
  --resource-ids vpc-xxxxx \
  --traffic-type ALL \
  --log-destination-type CloudWatchLogs

# Set up AWS Secrets Manager for API keys
aws secretsmanager create-secret \
  --name trendweaver/api-keys \
  --secret-string '{"claude_api_key":"...", "reddit_client_id":"..."}'
```

### Azure Security

```bash
# Enable Azure Key Vault
az keyvault create \
  --name trendweaver-vault \
  --resource-group trendweaver-rg

# Store secrets
az keyvault secret set \
  --vault-name trendweaver-vault \
  --name claude-api-key \
  --value <API_KEY>

# Enable App Service managed identity access
az keyvault set-policy \
  --name trendweaver-vault \
  --object-id <APP_SERVICE_OBJECT_ID> \
  --secret-permissions get list
```

---

## Summary

Cloud deployment considerations:

| Aspect | AWS | Azure |
|---|---|---|
| **Startup time** | 5-10 min | 5-10 min |
| **Scaling** | ASG, horizontal | App Service plans, vertical |
| **Cost (monthly)** | ~$200 (t3.large + RDS) | ~$150 (P1V2 + MySQL) |
| **Monitoring** | CloudWatch | Application Insights |
| **CI/CD** | CodePipeline | DevOps Pipelines |
| **Ease of setup** | CLI-based | Portal-friendly |

Choose based on:
- **AWS:** If you need fine-grained control and horizontal scaling
- **Azure:** If you're in Microsoft ecosystem (Office 365, Teams, etc.)
