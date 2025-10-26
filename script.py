
# Create comprehensive technical architecture documentation for the Human Risk Management Platform

architecture_doc = """
# HUMAN RISK MANAGEMENT PLATFORM - COMPLETE TECHNICAL ARCHITECTURE

## Executive Summary

This document provides the complete technical architecture for building a production-ready Human Risk Management Platform using the MERN stack with Python microservices. The platform serves dual purposes: offensive phishing simulation training and defensive ML-powered email detection.

## System Architecture Overview

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                              │
├─────────────┬──────────────┬─────────────┬─────────────────────┤
│  React Web  │   Browser    │   Email     │   Mobile PWA        │
│     App     │  Extensions  │   Add-ins   │                     │
└─────────────┴──────────────┴─────────────┴─────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    API GATEWAY / LOAD BALANCER                   │
│                    (NGINX / AWS ALB / Azure LB)                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                 ┌────────────┴────────────┐
                 ▼                         ▼
┌────────────────────────────┐  ┌──────────────────────────────┐
│   NODE.JS/EXPRESS LAYER    │  │  PYTHON ML MICROSERVICES     │
│  - REST API Endpoints      │  │  - Flask/FastAPI             │
│  - JWT Authentication      │  │  - Email Analysis            │
│  - WebSocket Server        │  │  - NLP Processing            │
│  - Business Logic          │  │  - ML Model Inference        │
│  - Rate Limiting           │  │  - Threat Intelligence       │
└────────────────────────────┘  └──────────────────────────────┘
                 │                         │
                 └────────────┬────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
├──────────────┬──────────────┬──────────────┬──────────────────┤
│   MongoDB    │    Redis     │  PostgreSQL  │  S3/Blob Storage │
│  (Primary)   │   (Cache)    │  (Optional)  │  (Attachments)   │
└──────────────┴──────────────┴──────────────┴──────────────────┘
```

### Technology Stack Details

#### Frontend Stack
- **React 18**: Component library with hooks and concurrent features
- **TypeScript**: Type safety and enhanced developer experience
- **Redux Toolkit**: Centralized state management
- **Material-UI v5**: Component library for rapid development
- **Recharts**: Data visualization library
- **Socket.io Client**: Real-time bidirectional communication
- **Monaco Editor**: Code editor for template builder
- **React Beautiful DnD**: Drag-and-drop functionality
- **Axios**: HTTP client with interceptors
- **React Router v6**: Client-side routing
- **React Query**: Server state management and caching

#### Backend Stack (Node.js)
- **Node.js 18+ LTS**: Runtime environment
- **Express.js**: Web application framework
- **Mongoose**: MongoDB ODM
- **JWT (jsonwebtoken)**: Authentication
- **bcrypt**: Password hashing
- **express-validator**: Input validation
- **helmet**: Security headers
- **cors**: Cross-origin resource sharing
- **express-rate-limit**: API rate limiting
- **winston**: Logging framework
- **socket.io**: WebSocket server
- **nodemailer**: Email sending
- **bull**: Redis-based job queue
- **passport**: Authentication middleware

#### ML Microservices (Python)
- **Flask/FastAPI**: API framework
- **scikit-learn**: ML algorithms
- **TensorFlow/Keras**: Deep learning
- **NLTK**: Natural language processing
- **spaCy**: Advanced NLP
- **BeautifulSoup4**: HTML parsing
- **email-parser**: Email content extraction
- **transformers (Hugging Face)**: BERT models for text analysis
- **pandas/numpy**: Data manipulation
- **requests**: HTTP client
- **celery**: Distributed task queue

#### Databases & Caching
- **MongoDB 6.0+**: Primary database
  - Collections: users, campaigns, templates, emails, reports, groups
- **Redis 7.0+**: Caching and job queues
  - Session storage
  - Rate limiting
  - Real-time analytics
  - Job queues
- **PostgreSQL** (Optional): Time-series data for analytics

#### Infrastructure & DevOps
- **Docker**: Containerization
- **Docker Compose**: Local development orchestration
- **Kubernetes**: Production orchestration (optional)
- **GitHub Actions**: CI/CD pipeline
- **AWS Services**:
  - EC2: Compute instances
  - ECS/EKS: Container orchestration
  - RDS: Managed databases
  - ElastiCache: Redis hosting
  - S3: File storage
  - CloudFront: CDN
  - Route 53: DNS
  - ALB: Load balancing
  - CloudWatch: Monitoring
- **Azure Alternatives**:
  - App Service
  - AKS
  - Cosmos DB
  - Azure Cache for Redis
  - Blob Storage
  - Application Insights

## Database Schema Design

### MongoDB Collections

#### 1. Users Collection
```javascript
{
  _id: ObjectId,
  email: String (unique, indexed),
  passwordHash: String,
  firstName: String,
  lastName: String,
  department: String,
  role: String, // 'super_admin', 'campaign_manager', 'analyst', 'employee'
  riskScore: Number, // 0-100
  riskScoreHistory: [{
    score: Number,
    timestamp: Date
  }],
  organizationId: ObjectId,
  groups: [ObjectId],
  trainingProgress: {
    completedModules: [ObjectId],
    assignedModules: [ObjectId],
    completionPercentage: Number,
    lastCompletedDate: Date
  },
  campaignHistory: [{
    campaignId: ObjectId,
    result: String, // 'clicked', 'reported', 'ignored', 'failed'
    timestamp: Date
  }],
  achievements: [{
    achievementId: ObjectId,
    unlockedDate: Date
  }],
  points: Number,
  level: Number,
  streak: Number,
  preferences: {
    emailNotifications: Boolean,
    language: String,
    timezone: String
  },
  lastLoginAt: Date,
  createdAt: Date,
  updatedAt: Date,
  isActive: Boolean
}
```

#### 2. Campaigns Collection
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  type: String, // 'email', 'quishing', 'vishing', 'smishing', 'bec'
  status: String, // 'draft', 'scheduled', 'active', 'paused', 'completed'
  templateId: ObjectId,
  organizationId: ObjectId,
  createdBy: ObjectId,
  targetUsers: [{
    userId: ObjectId,
    status: String, // 'pending', 'sent', 'clicked', 'reported', 'failed'
    sentAt: Date,
    clickedAt: Date,
    reportedAt: Date,
    ipAddress: String,
    userAgent: String,
    geolocation: Object
  }],
  targetGroups: [ObjectId],
  scheduling: {
    startDate: Date,
    endDate: Date,
    recurring: Boolean,
    frequency: String, // 'daily', 'weekly', 'monthly'
    sendWindow: {
      startHour: Number,
      endHour: Number
    }
  },
  abTesting: {
    enabled: Boolean,
    variants: [{
      templateId: ObjectId,
      percentage: Number,
      results: Object
    }]
  },
  landingPage: {
    templateId: ObjectId,
    customHtml: String,
    captureCredentials: Boolean,
    trainingMessage: String
  },
  trainingAssignment: {
    autoAssign: Boolean,
    moduleIds: [ObjectId],
    escalationRules: [{
      failureCount: Number,
      action: String,
      notifyManager: Boolean
    }]
  },
  metrics: {
    totalSent: Number,
    totalClicked: Number,
    totalReported: Number,
    totalFailed: Number,
    clickRate: Number,
    reportRate: Number,
    failureRate: Number
  },
  createdAt: Date,
  updatedAt: Date
}
```

#### 3. Templates Collection
```javascript
{
  _id: ObjectId,
  name: String,
  description: String,
  category: String, // 'banking', 'hr', 'it_support', 'shipping', 'security'
  type: String, // 'email', 'landing_page', 'sms', 'voice'
  difficulty: String, // 'easy', 'medium', 'hard'
  content: {
    subject: String,
    from: String,
    html: String,
    text: String,
    attachments: [String]
  },
  indicators: [{
    type: String, // 'suspicious_link', 'urgency', 'typo', 'spoofed_domain'
    description: String,
    severity: String
  }],
  organizationId: ObjectId,
  createdBy: ObjectId,
  isPublic: Boolean,
  isCommunity: Boolean,
  stats: {
    timesUsed: Number,
    averageClickRate: Number,
    averageReportRate: Number,
    rating: Number,
    reviewCount: Number
  },
  tags: [String],
  version: Number,
  versionHistory: [{
    version: Number,
    changes: String,
    updatedBy: ObjectId,
    updatedAt: Date
  }],
  createdAt: Date,
  updatedAt: Date
}
```

#### 4. DetectedEmails Collection
```javascript
{
  _id: ObjectId,
  organizationId: ObjectId,
  sender: String,
  recipient: String,
  subject: String,
  body: String,
  headers: Object,
  receivedAt: Date,
  mlAnalysis: {
    threatScore: Number, // 0-100
    classification: String, // 'safe', 'suspicious', 'phishing', 'malware'
    confidence: Number,
    modelVersion: String,
    features: {
      suspiciousLinks: Number,
      urgencyScore: Number,
      sentimentScore: Number,
      domainAge: Number,
      hasAttachment: Boolean,
      spoofedSender: Boolean
    },
    explanations: [{
      indicator: String,
      importance: Number,
      description: String
    }]
  },
  threatIntelligence: {
    domainReputation: Object,
    ipReputation: Object,
    virusTotalResults: Object,
    knownIndicators: [String]
  },
  attachments: [{
    filename: String,
    filesize: Number,
    mimetype: String,
    hash: String,
    scanResults: Object
  }],
  status: String, // 'pending', 'reviewed', 'quarantined', 'blocked', 'delivered'
  actionTaken: String,
  reviewedBy: ObjectId,
  reviewedAt: Date,
  userReported: Boolean,
  reportedBy: ObjectId,
  reportedAt: Date,
  falsePositive: Boolean,
  notes: String,
  createdAt: Date,
  updatedAt: Date
}
```

#### 5. TrainingModules Collection
```javascript
{
  _id: ObjectId,
  title: String,
  description: String,
  category: String,
  duration: Number, // in minutes
  content: {
    type: String, // 'video', 'interactive', 'quiz', 'document'
    url: String,
    quiz: [{
      question: String,
      options: [String],
      correctAnswer: Number,
      explanation: String
    }]
  },
  difficulty: String,
  prerequisites: [ObjectId],
  certificate: Boolean,
  organizationId: ObjectId,
  isPublic: Boolean,
  stats: {
    enrollments: Number,
    completions: Number,
    averageScore: Number,
    averageTime: Number
  },
  tags: [String],
  createdAt: Date,
  updatedAt: Date
}
```

#### 6. Reports Collection
```javascript
{
  _id: ObjectId,
  organizationId: ObjectId,
  type: String, // 'campaign', 'compliance', 'user', 'organization'
  format: String, // 'pdf', 'csv', 'excel', 'json'
  complianceFramework: String, // 'nist', 'iso27001', 'gdpr', 'hipaa'
  dateRange: {
    startDate: Date,
    endDate: Date
  },
  filters: Object,
  data: Object,
  generatedBy: ObjectId,
  scheduled: Boolean,
  frequency: String,
  nextRun: Date,
  fileUrl: String,
  createdAt: Date
}
```

### Redis Data Structures

#### 1. Session Storage
```
Key: session:{sessionId}
Type: Hash
TTL: 24 hours
Fields: {
  userId: String,
  email: String,
  role: String,
  loginAt: Timestamp
}
```

#### 2. Real-time Campaign Metrics
```
Key: campaign:{campaignId}:metrics
Type: Hash
Fields: {
  sent: Number,
  clicked: Number,
  reported: Number,
  failed: Number
}
```

#### 3. Rate Limiting
```
Key: ratelimit:{userId}:{endpoint}
Type: String (counter)
TTL: 1 hour
```

#### 4. Job Queue (Bull)
```
Queue Names:
- email-sending
- ml-analysis
- report-generation
- notification-dispatch
```

## API Architecture

### REST API Endpoints

#### Authentication Endpoints
```
POST   /api/v1/auth/register          - Register new user
POST   /api/v1/auth/login             - Login user
POST   /api/v1/auth/logout            - Logout user
POST   /api/v1/auth/refresh-token     - Refresh JWT token
POST   /api/v1/auth/forgot-password   - Request password reset
POST   /api/v1/auth/reset-password    - Reset password
GET    /api/v1/auth/verify-email      - Verify email address
```

#### User Management Endpoints
```
GET    /api/v1/users                  - List all users (paginated)
GET    /api/v1/users/:id              - Get user details
POST   /api/v1/users                  - Create new user
PUT    /api/v1/users/:id              - Update user
DELETE /api/v1/users/:id              - Delete user
GET    /api/v1/users/:id/risk-score   - Get user risk score history
POST   /api/v1/users/import           - Bulk import users (CSV)
GET    /api/v1/users/export           - Export users
```

#### Campaign Management Endpoints
```
GET    /api/v1/campaigns              - List campaigns
GET    /api/v1/campaigns/:id          - Get campaign details
POST   /api/v1/campaigns              - Create campaign
PUT    /api/v1/campaigns/:id          - Update campaign
DELETE /api/v1/campaigns/:id          - Delete campaign
POST   /api/v1/campaigns/:id/launch   - Launch campaign
POST   /api/v1/campaigns/:id/pause    - Pause campaign
GET    /api/v1/campaigns/:id/stats    - Get campaign statistics
GET    /api/v1/campaigns/:id/export   - Export campaign results
```

#### Template Management Endpoints
```
GET    /api/v1/templates              - List templates
GET    /api/v1/templates/:id          - Get template
POST   /api/v1/templates              - Create template
PUT    /api/v1/templates/:id          - Update template
DELETE /api/v1/templates/:id          - Delete template
POST   /api/v1/templates/:id/clone    - Clone template
GET    /api/v1/templates/community    - Get community templates
POST   /api/v1/templates/:id/rate     - Rate template
```

#### Email Detection Endpoints
```
GET    /api/v1/detection/emails       - List detected emails
GET    /api/v1/detection/emails/:id   - Get email details
POST   /api/v1/detection/analyze      - Analyze email
POST   /api/v1/detection/report       - User report phishing
PUT    /api/v1/detection/emails/:id   - Update email status
POST   /api/v1/detection/quarantine   - Quarantine email
POST   /api/v1/detection/whitelist    - Whitelist sender
```

#### Training Endpoints
```
GET    /api/v1/training/modules       - List training modules
GET    /api/v1/training/modules/:id   - Get module details
POST   /api/v1/training/enroll        - Enroll in training
POST   /api/v1/training/complete      - Mark module complete
POST   /api/v1/training/quiz-submit   - Submit quiz answers
GET    /api/v1/training/progress      - Get training progress
GET    /api/v1/training/certificates  - Get certificates
```

#### Analytics & Reporting Endpoints
```
GET    /api/v1/analytics/dashboard    - Dashboard metrics
GET    /api/v1/analytics/organization - Organization overview
GET    /api/v1/analytics/department   - Department breakdown
GET    /api/v1/analytics/trends       - Historical trends
POST   /api/v1/reports/generate       - Generate report
GET    /api/v1/reports                - List reports
GET    /api/v1/reports/:id/download   - Download report
```

### ML Microservice API

#### Python Flask/FastAPI Endpoints
```
POST   /ml/v1/analyze-email           - Analyze email content
POST   /ml/v1/analyze-url             - Analyze URL
POST   /ml/v1/analyze-attachment      - Analyze file attachment
POST   /ml/v1/threat-score            - Calculate threat score
POST   /ml/v1/extract-features        - Extract email features
GET    /ml/v1/model-info              - Get model information
POST   /ml/v1/feedback                - Submit model feedback
POST   /ml/v1/retrain                 - Trigger model retraining
```

## ML Model Architecture

### Email Phishing Detection Pipeline

#### 1. Feature Extraction
```python
Features:
- URL features: domain age, HTTPS, suspicious TLDs, URL length
- Text features: urgency words, sentiment analysis, spelling errors
- Sender features: spoofed domain, reputation score, DMARC/SPF
- Content features: embedded links, attachments, HTML complexity
- Metadata: received time, header analysis, routing path
```

#### 2. Models
```
Primary Model: Random Forest Classifier
- Features: 50+ engineered features
- Training: Balanced dataset with SMOTE
- Accuracy target: 95%+

Secondary Model: LSTM Neural Network
- Input: Email text sequences
- Embedding: Word2Vec or BERT
- Architecture: Bidirectional LSTM + Dense layers

Ensemble: Voting classifier combining both models
```

#### 3. Explainable AI
```python
- SHAP values for feature importance
- LIME for local explanations
- Attention weights for neural networks
- Rule extraction for decision trees
```

### NLP Processing Pipeline
```
1. Text Preprocessing
   - Lowercase conversion
   - Remove HTML tags
   - Tokenization
   - Stop word removal
   - Lemmatization

2. Feature Engineering
   - TF-IDF vectorization
   - Word embeddings (Word2Vec, GloVe)
   - BERT contextual embeddings
   - Named entity recognition

3. Sentiment Analysis
   - Urgency detection
   - Emotional manipulation indicators
   - Authority claim detection

4. URL Analysis
   - Domain extraction
   - Homograph detection
   - Typosquatting identification
   - Shortened URL expansion
```

## Security Implementation

### Authentication & Authorization

#### JWT Implementation
```javascript
// JWT payload structure
{
  userId: ObjectId,
  email: String,
  role: String,
  organizationId: ObjectId,
  iat: Number,
  exp: Number
}

// Token lifecycle
- Access token: 15 minutes expiry
- Refresh token: 7 days expiry, stored in httpOnly cookie
- Token rotation on refresh
```

#### Role-Based Access Control (RBAC)
```javascript
const permissions = {
  super_admin: ['*'],
  campaign_manager: [
    'campaigns:read',
    'campaigns:write',
    'templates:read',
    'templates:write',
    'users:read'
  ],
  analyst: [
    'detection:read',
    'detection:write',
    'analytics:read'
  ],
  employee: [
    'training:read',
    'profile:read',
    'profile:write'
  ]
};
```

### Data Protection

#### Encryption
```
- At rest: AES-256 for sensitive fields
- In transit: TLS 1.3
- Passwords: bcrypt with salt rounds 12
- Credentials captured: RSA encryption before storage
```

#### Data Anonymization
```javascript
// For analytics and reporting
{
  userId: hash(userId), // One-way hash
  department: department,
  riskScore: riskScore,
  // PII removed
}
```

### Input Validation
```javascript
// Using express-validator
const campaignValidation = [
  body('name').trim().isLength({ min: 3, max: 100 }),
  body('type').isIn(['email', 'quishing', 'vishing', 'smishing', 'bec']),
  body('targetUsers').isArray().notEmpty(),
  body('scheduling.startDate').isISO8601()
];
```

### API Security

#### Rate Limiting
```javascript
const limiter = rateLimit({
  windowMs: 15 * 60 * 1000, // 15 minutes
  max: 100, // Limit each IP to 100 requests per windowMs
  standardHeaders: true,
  legacyHeaders: false,
  handler: (req, res) => {
    res.status(429).json({
      error: 'Too many requests'
    });
  }
});
```

#### CORS Configuration
```javascript
const corsOptions = {
  origin: process.env.ALLOWED_ORIGINS.split(','),
  credentials: true,
  optionsSuccessStatus: 200
};
```

#### Security Headers (Helmet)
```javascript
app.use(helmet({
  contentSecurityPolicy: {
    directives: {
      defaultSrc: ["'self'"],
      styleSrc: ["'self'", "'unsafe-inline'"],
      scriptSrc: ["'self'"],
      imgSrc: ["'self'", 'data:', 'https:']
    }
  },
  hsts: {
    maxAge: 31536000,
    includeSubDomains: true,
    preload: true
  }
}));
```

## Real-time Features

### WebSocket Implementation

#### Socket.io Events
```javascript
// Server-side events
io.on('connection', (socket) => {
  socket.on('join-dashboard', (userId) => {
    socket.join(`user-${userId}`);
  });
  
  socket.on('join-campaign', (campaignId) => {
    socket.join(`campaign-${campaignId}`);
  });
});

// Emit events
io.to(`campaign-${campaignId}`).emit('campaign-update', data);
io.to(`user-${userId}`).emit('notification', notification);
```

#### Real-time Updates
```
- Campaign progress (click events)
- New email detections
- Risk score changes
- Training completions
- System alerts
```

## Browser Extension Architecture

### Chrome Extension Manifest V3

```json
{
  "manifest_version": 3,
  "name": "HRM Email Security",
  "version": "1.0.0",
  "permissions": [
    "activeTab",
    "storage",
    "notifications"
  ],
  "host_permissions": [
    "https://mail.google.com/*",
    "https://outlook.office.com/*"
  ],
  "background": {
    "service_worker": "background.js"
  },
  "content_scripts": [{
    "matches": ["https://mail.google.com/*"],
    "js": ["content-script.js"],
    "css": ["styles.css"]
  }],
  "action": {
    "default_popup": "popup.html",
    "default_icon": "icon.png"
  }
}
```

### Email Add-in Architecture

#### Outlook Add-in
```xml
<!-- manifest.xml -->
<OfficeApp>
  <Id>unique-guid</Id>
  <Version>1.0.0.0</Version>
  <ProviderName>Your Company</ProviderName>
  <DefaultLocale>en-US</DefaultLocale>
  <DisplayName DefaultValue="HRM Security" />
  <Description DefaultValue="Real-time email threat detection" />
  <Hosts>
    <Host Name="Mailbox" />
  </Hosts>
  <Requirements>
    <Sets>
      <Set Name="Mailbox" MinVersion="1.1" />
    </Sets>
  </Requirements>
  <FormSettings>
    <Form xsi:type="ItemRead">
      <DesktopSettings>
        <SourceLocation DefaultValue="https://yourdomain.com/outlook-addin/" />
      </DesktopSettings>
    </Form>
  </FormSettings>
</OfficeApp>
```

"""

print("Architecture documentation created")
print(f"Length: {len(architecture_doc)} characters")
