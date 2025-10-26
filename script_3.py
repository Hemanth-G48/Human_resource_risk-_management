
import csv

# Create comprehensive deployment configuration files as CSV for easy reference

deployment_files = []

# Docker Compose Configuration
deployment_files.append({
    'File': 'docker-compose.yml',
    'Purpose': 'Local development orchestration',
    'Content': '''version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - REACT_APP_API_URL=http://localhost:5000
      - REACT_APP_WS_URL=ws://localhost:5000
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - MONGODB_URI=mongodb://mongodb:27017/hrm
      - REDIS_HOST=redis
      - JWT_ACCESS_SECRET=${JWT_ACCESS_SECRET}
      - JWT_REFRESH_SECRET=${JWT_REFRESH_SECRET}
    depends_on:
      - mongodb
      - redis
      - ml-service

  ml-service:
    build: ./ml-service
    ports:
      - "5001:5001"
    environment:
      - VIRUSTOTAL_API_KEY=${VIRUSTOTAL_API_KEY}

  mongodb:
    image: mongo:6.0
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

  worker:
    build: ./backend
    command: node worker.js
    environment:
      - MONGODB_URI=mongodb://mongodb:27017/hrm
      - REDIS_HOST=redis
    depends_on:
      - mongodb
      - redis

volumes:
  mongodb_data:
  redis_data:'''
})

# GitHub Actions CI/CD
deployment_files.append({
    'File': '.github/workflows/deploy.yml',
    'Purpose': 'Automated CI/CD pipeline',
    'Content': '''name: Deploy to AWS

on:
  push:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-node@v3
        with:
          node-version: '18'
      - run: npm ci
      - run: npm test

  build-and-deploy:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1

      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1

      - name: Build and push Docker images
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/hrm-backend:$IMAGE_TAG ./backend
          docker push $ECR_REGISTRY/hrm-backend:$IMAGE_TAG
          
          docker build -t $ECR_REGISTRY/hrm-frontend:$IMAGE_TAG ./frontend
          docker push $ECR_REGISTRY/hrm-frontend:$IMAGE_TAG

      - name: Deploy to ECS
        run: |
          aws ecs update-service --cluster hrm-cluster --service hrm-backend --force-new-deployment
          aws ecs update-service --cluster hrm-cluster --service hrm-frontend --force-new-deployment'''
})

# Kubernetes Deployment
deployment_files.append({
    'File': 'k8s/backend-deployment.yaml',
    'Purpose': 'Kubernetes backend deployment',
    'Content': '''apiVersion: apps/v1
kind: Deployment
metadata:
  name: hrm-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: hrm-backend
  template:
    metadata:
      labels:
        app: hrm-backend
    spec:
      containers:
      - name: backend
        image: your-registry/hrm-backend:latest
        ports:
        - containerPort: 5000
        env:
        - name: MONGODB_URI
          valueFrom:
            secretKeyRef:
              name: hrm-secrets
              key: mongodb-uri
        - name: REDIS_HOST
          value: redis-service
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 5000
          initialDelaySeconds: 5
          periodSeconds: 5'''
})

# Nginx Configuration
deployment_files.append({
    'File': 'nginx.conf',
    'Purpose': 'Reverse proxy and load balancing',
    'Content': '''upstream backend {
    least_conn;
    server backend1:5000;
    server backend2:5000;
    server backend3:5000;
}

upstream ml_service {
    server ml-service:5001;
}

server {
    listen 80;
    server_name hrm.example.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name hrm.example.com;

    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # Frontend
    location / {
        root /usr/share/nginx/html;
        try_files $uri $uri/ /index.html;
        
        # Security headers
        add_header X-Frame-Options "DENY" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
    }

    # Backend API
    location /api/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        
        # Rate limiting
        limit_req zone=api_limit burst=20 nodelay;
    }

    # ML Service
    location /ml/ {
        proxy_pass http://ml_service;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # WebSocket
    location /socket.io/ {
        proxy_pass http://backend;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}

# Rate limiting
limit_req_zone $binary_remote_addr zone=api_limit:10m rate=10r/s;'''
})

# Environment Variables Template
deployment_files.append({
    'File': '.env.example',
    'Purpose': 'Environment variables template',
    'Content': '''# Server Configuration
NODE_ENV=production
PORT=5000
API_VERSION=v1

# Database
MONGODB_URI=mongodb://localhost:27017/hrm
MONGODB_MAX_POOL_SIZE=50

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=

# JWT Secrets (Generate with: openssl rand -base64 64)
JWT_ACCESS_SECRET=your-access-secret-here
JWT_REFRESH_SECRET=your-refresh-secret-here

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@example.com
SMTP_PASS=your-app-password

# Application URLs
APP_URL=https://hrm.example.com
FRONTEND_URL=https://hrm.example.com

# ML Service
ML_SERVICE_URL=http://localhost:5001

# External APIs
VIRUSTOTAL_API_KEY=your-virustotal-key
ABUSEIPDB_API_KEY=your-abuseipdb-key

# File Storage
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
AWS_S3_BUCKET=hrm-attachments
AWS_REGION=us-east-1

# Monitoring
SENTRY_DSN=your-sentry-dsn
NEW_RELIC_LICENSE_KEY=your-newrelic-key

# Feature Flags
ENABLE_COMMUNITY_TEMPLATES=true
ENABLE_GAMIFICATION=true
ENABLE_INTEGRATIONS=true'''
})

# Save to CSV
with open('deployment-configuration.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['File', 'Purpose', 'Content'])
    writer.writeheader()
    writer.writerows(deployment_files)

print("✅ Deployment configuration files created")
print(f"Total configuration files: {len(deployment_files)}")

# Create quick start guide
quickstart = """
HUMAN RISK MANAGEMENT PLATFORM - QUICK START GUIDE
===================================================

1. PREREQUISITES
   - Node.js 18+ and npm
   - Python 3.10+
   - Docker and Docker Compose
   - MongoDB 6.0+
   - Redis 7.0+
   - Git

2. CLONE AND SETUP
   ```bash
   git clone https://github.com/your-org/hrm-platform.git
   cd hrm-platform
   
   # Copy environment variables
   cp .env.example .env
   # Edit .env with your configuration
   
   # Install dependencies
   cd backend && npm install
   cd ../frontend && npm install
   cd ../ml-service && pip install -r requirements.txt
   ```

3. DATABASE SETUP
   ```bash
   # Start MongoDB
   docker run -d -p 27017:27017 --name mongodb mongo:6.0
   
   # Start Redis
   docker run -d -p 6379:6379 --name redis redis:7-alpine
   
   # Run database migrations
   cd backend && npm run migrate
   ```

4. START SERVICES (Development)
   ```bash
   # Terminal 1 - Backend
   cd backend
   npm run dev
   
   # Terminal 2 - Frontend
   cd frontend
   npm start
   
   # Terminal 3 - ML Service
   cd ml-service
   python app.py
   
   # Terminal 4 - Worker (optional)
   cd backend
   npm run worker
   ```

5. START WITH DOCKER COMPOSE (Easier)
   ```bash
   docker-compose up -d
   ```
   
   Access:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000
   - ML Service: http://localhost:5001

6. CREATE ADMIN USER
   ```bash
   cd backend
   npm run create-admin
   # Follow prompts to create admin account
   ```

7. TEST THE PLATFORM
   - Login with admin credentials
   - Navigate to Templates library
   - Create a test campaign
   - Add yourself as target user
   - Launch campaign and check email

8. PRODUCTION DEPLOYMENT

   AWS ECS Deployment:
   ```bash
   # Build and push Docker images
   ./scripts/build-and-push.sh
   
   # Deploy to ECS
   ./scripts/deploy-ecs.sh
   ```
   
   Kubernetes Deployment:
   ```bash
   # Apply configurations
   kubectl apply -f k8s/
   
   # Check deployment
   kubectl get pods
   kubectl get services
   ```

9. MONITORING
   - CloudWatch Dashboard: https://console.aws.amazon.com/cloudwatch
   - Application Logs: kubectl logs -f deployment/hrm-backend
   - Health Check: curl http://localhost:5000/health

10. TROUBLESHOOTING
    
    Backend won't start:
    - Check MongoDB connection
    - Verify environment variables
    - Check port availability
    
    ML service errors:
    - Ensure Python dependencies installed
    - Check model files in data/models/
    - Verify API keys for threat intelligence
    
    Email not sending:
    - Verify SMTP configuration
    - Check firewall rules
    - Enable "Less secure apps" or use app password

11. NEXT STEPS
    - Configure SSO integration
    - Set up SIEM connector
    - Import user directory
    - Customize templates
    - Configure compliance reports

For detailed documentation, visit: https://docs.hrm-platform.com
"""

with open('QUICKSTART.txt', 'w') as f:
    f.write(quickstart)

print("✅ Quick start guide created")
print("\nFiles created:")
print("- deployment-configuration.csv")
print("- QUICKSTART.txt")
