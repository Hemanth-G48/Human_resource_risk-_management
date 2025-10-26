
# Create comprehensive implementation guide

implementation_guide = """
# IMPLEMENTATION GUIDE - HUMAN RISK MANAGEMENT PLATFORM

## Phase 1: Core Foundation (Weeks 1-8)

### Week 1-2: Environment Setup & Database Design

#### Local Development Environment
```bash
# Install dependencies
node --version  # v18+ required
npm --version   # v9+ required
python --version  # 3.10+ required
docker --version  # Latest stable

# Create project structure
mkdir hrm-platform && cd hrm-platform
mkdir -p backend frontend ml-service browser-extension email-addins infrastructure

# Initialize repositories
cd backend && npm init -y
cd ../frontend && npx create-react-app . --template typescript
cd ../ml-service && python -m venv venv && source venv/bin/activate
```

#### MongoDB Setup
```javascript
// backend/config/database.js
const mongoose = require('mongoose');

const connectDB = async () => {
  try {
    const conn = await mongoose.connect(process.env.MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true,
      serverSelectionTimeoutMS: 5000,
      maxPoolSize: 50
    });
    
    console.log(`MongoDB Connected: ${conn.connection.host}`);
    
    // Create indexes
    await createIndexes();
  } catch (error) {
    console.error(`Error: ${error.message}`);
    process.exit(1);
  }
};

const createIndexes = async () => {
  const db = mongoose.connection.db;
  
  // Users collection indexes
  await db.collection('users').createIndex({ email: 1 }, { unique: true });
  await db.collection('users').createIndex({ organizationId: 1 });
  await db.collection('users').createIndex({ department: 1 });
  await db.collection('users').createIndex({ riskScore: -1 });
  
  // Campaigns collection indexes
  await db.collection('campaigns').createIndex({ status: 1, startDate: -1 });
  await db.collection('campaigns').createIndex({ organizationId: 1 });
  
  // DetectedEmails collection indexes
  await db.collection('detectedemails').createIndex({ 
    'mlAnalysis.threatScore': -1, 
    receivedAt: -1 
  });
  await db.collection('detectedemails').createIndex({ status: 1 });
  await db.collection('detectedemails').createIndex({ organizationId: 1, receivedAt: -1 });
  
  console.log('Database indexes created');
};

module.exports = connectDB;
```

#### Redis Setup
```javascript
// backend/config/redis.js
const Redis = require('ioredis');

const redisClient = new Redis({
  host: process.env.REDIS_HOST || 'localhost',
  port: process.env.REDIS_PORT || 6379,
  password: process.env.REDIS_PASSWORD,
  retryStrategy: (times) => {
    const delay = Math.min(times * 50, 2000);
    return delay;
  },
  maxRetriesPerRequest: 3
});

redisClient.on('connect', () => {
  console.log('Redis connected');
});

redisClient.on('error', (err) => {
  console.error('Redis error:', err);
});

module.exports = redisClient;
```

### Week 3-4: Authentication & User Management

#### User Model
```javascript
// backend/models/User.js
const mongoose = require('mongoose');
const bcrypt = require('bcrypt');

const userSchema = new mongoose.Schema({
  email: {
    type: String,
    required: true,
    unique: true,
    lowercase: true,
    trim: true
  },
  passwordHash: {
    type: String,
    required: true
  },
  firstName: {
    type: String,
    required: true
  },
  lastName: {
    type: String,
    required: true
  },
  department: {
    type: String,
    required: true
  },
  role: {
    type: String,
    enum: ['super_admin', 'campaign_manager', 'analyst', 'employee'],
    default: 'employee'
  },
  riskScore: {
    type: Number,
    default: 50,
    min: 0,
    max: 100
  },
  riskScoreHistory: [{
    score: Number,
    timestamp: Date
  }],
  organizationId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Organization',
    required: true
  },
  groups: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Group'
  }],
  trainingProgress: {
    completedModules: [{
      type: mongoose.Schema.Types.ObjectId,
      ref: 'TrainingModule'
    }],
    assignedModules: [{
      type: mongoose.Schema.Types.ObjectId,
      ref: 'TrainingModule'
    }],
    completionPercentage: {
      type: Number,
      default: 0
    }
  },
  campaignHistory: [{
    campaignId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'Campaign'
    },
    result: {
      type: String,
      enum: ['clicked', 'reported', 'ignored', 'failed']
    },
    timestamp: Date
  }],
  points: {
    type: Number,
    default: 0
  },
  level: {
    type: Number,
    default: 1
  },
  isActive: {
    type: Boolean,
    default: true
  },
  lastLoginAt: Date
}, {
  timestamps: true
});

// Hash password before saving
userSchema.pre('save', async function(next) {
  if (!this.isModified('passwordHash')) return next();
  
  const salt = await bcrypt.genSalt(12);
  this.passwordHash = await bcrypt.hash(this.passwordHash, salt);
  next();
});

// Compare password method
userSchema.methods.comparePassword = async function(candidatePassword) {
  return await bcrypt.compare(candidatePassword, this.passwordHash);
};

// Update risk score
userSchema.methods.updateRiskScore = async function(newScore) {
  this.riskScoreHistory.push({
    score: this.riskScore,
    timestamp: new Date()
  });
  this.riskScore = newScore;
  await this.save();
};

module.exports = mongoose.model('User', userSchema);
```

#### JWT Authentication
```javascript
// backend/middleware/auth.js
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const redisClient = require('../config/redis');

const generateAccessToken = (user) => {
  return jwt.sign(
    {
      userId: user._id,
      email: user.email,
      role: user.role,
      organizationId: user.organizationId
    },
    process.env.JWT_ACCESS_SECRET,
    { expiresIn: '15m' }
  );
};

const generateRefreshToken = (user) => {
  return jwt.sign(
    {
      userId: user._id
    },
    process.env.JWT_REFRESH_SECRET,
    { expiresIn: '7d' }
  );
};

const authenticate = async (req, res, next) => {
  try {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
      return res.status(401).json({ error: 'No token provided' });
    }
    
    const token = authHeader.substring(7);
    
    // Check if token is blacklisted
    const isBlacklisted = await redisClient.get(`blacklist:${token}`);
    if (isBlacklisted) {
      return res.status(401).json({ error: 'Token revoked' });
    }
    
    const decoded = jwt.verify(token, process.env.JWT_ACCESS_SECRET);
    
    const user = await User.findById(decoded.userId).select('-passwordHash');
    if (!user || !user.isActive) {
      return res.status(401).json({ error: 'User not found' });
    }
    
    req.user = user;
    req.userId = user._id;
    req.organizationId = user.organizationId;
    
    next();
  } catch (error) {
    if (error.name === 'TokenExpiredError') {
      return res.status(401).json({ error: 'Token expired' });
    }
    res.status(401).json({ error: 'Invalid token' });
  }
};

const authorize = (...roles) => {
  return (req, res, next) => {
    if (!req.user) {
      return res.status(401).json({ error: 'Unauthorized' });
    }
    
    if (!roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Insufficient permissions' });
    }
    
    next();
  };
};

module.exports = {
  generateAccessToken,
  generateRefreshToken,
  authenticate,
  authorize
};
```

#### Auth Controller
```javascript
// backend/controllers/authController.js
const User = require('../models/User');
const { generateAccessToken, generateRefreshToken } = require('../middleware/auth');
const redisClient = require('../config/redis');

exports.register = async (req, res) => {
  try {
    const { email, password, firstName, lastName, department, organizationId } = req.body;
    
    const existingUser = await User.findOne({ email });
    if (existingUser) {
      return res.status(400).json({ error: 'User already exists' });
    }
    
    const user = new User({
      email,
      passwordHash: password,
      firstName,
      lastName,
      department,
      organizationId
    });
    
    await user.save();
    
    const accessToken = generateAccessToken(user);
    const refreshToken = generateRefreshToken(user);
    
    // Store refresh token in Redis
    await redisClient.setex(
      `refresh:${user._id}`,
      7 * 24 * 60 * 60,
      refreshToken
    );
    
    res.status(201).json({
      user: {
        id: user._id,
        email: user.email,
        firstName: user.firstName,
        lastName: user.lastName,
        role: user.role
      },
      accessToken,
      refreshToken
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.login = async (req, res) => {
  try {
    const { email, password } = req.body;
    
    const user = await User.findOne({ email, isActive: true });
    if (!user) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }
    
    const isMatch = await user.comparePassword(password);
    if (!isMatch) {
      return res.status(401).json({ error: 'Invalid credentials' });
    }
    
    // Update last login
    user.lastLoginAt = new Date();
    await user.save();
    
    const accessToken = generateAccessToken(user);
    const refreshToken = generateRefreshToken(user);
    
    await redisClient.setex(
      `refresh:${user._id}`,
      7 * 24 * 60 * 60,
      refreshToken
    );
    
    res.json({
      user: {
        id: user._id,
        email: user.email,
        firstName: user.firstName,
        lastName: user.lastName,
        role: user.role,
        riskScore: user.riskScore
      },
      accessToken,
      refreshToken
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.logout = async (req, res) => {
  try {
    const token = req.headers.authorization?.substring(7);
    
    // Blacklist current token
    await redisClient.setex(
      `blacklist:${token}`,
      15 * 60, // 15 minutes (token TTL)
      '1'
    );
    
    // Remove refresh token
    await redisClient.del(`refresh:${req.userId}`);
    
    res.json({ message: 'Logged out successfully' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.refreshToken = async (req, res) => {
  try {
    const { refreshToken } = req.body;
    
    const decoded = jwt.verify(refreshToken, process.env.JWT_REFRESH_SECRET);
    
    // Verify refresh token in Redis
    const storedToken = await redisClient.get(`refresh:${decoded.userId}`);
    if (storedToken !== refreshToken) {
      return res.status(401).json({ error: 'Invalid refresh token' });
    }
    
    const user = await User.findById(decoded.userId);
    if (!user || !user.isActive) {
      return res.status(401).json({ error: 'User not found' });
    }
    
    const newAccessToken = generateAccessToken(user);
    
    res.json({ accessToken: newAccessToken });
  } catch (error) {
    res.status(401).json({ error: 'Invalid refresh token' });
  }
};
```

### Week 5-6: Campaign Management System

#### Campaign Model
```javascript
// backend/models/Campaign.js
const mongoose = require('mongoose');

const campaignSchema = new mongoose.Schema({
  name: {
    type: String,
    required: true
  },
  description: String,
  type: {
    type: String,
    enum: ['email', 'quishing', 'vishing', 'smishing', 'bec'],
    required: true
  },
  status: {
    type: String,
    enum: ['draft', 'scheduled', 'active', 'paused', 'completed'],
    default: 'draft'
  },
  templateId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Template',
    required: true
  },
  organizationId: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'Organization',
    required: true
  },
  createdBy: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  targetUsers: [{
    userId: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    status: {
      type: String,
      enum: ['pending', 'sent', 'clicked', 'reported', 'failed'],
      default: 'pending'
    },
    sentAt: Date,
    clickedAt: Date,
    reportedAt: Date,
    ipAddress: String,
    userAgent: String
  }],
  scheduling: {
    startDate: Date,
    endDate: Date,
    recurring: {
      type: Boolean,
      default: false
    },
    frequency: {
      type: String,
      enum: ['daily', 'weekly', 'monthly']
    }
  },
  metrics: {
    totalSent: { type: Number, default: 0 },
    totalClicked: { type: Number, default: 0 },
    totalReported: { type: Number, default: 0 },
    totalFailed: { type: Number, default: 0 },
    clickRate: { type: Number, default: 0 },
    reportRate: { type: Number, default: 0 },
    failureRate: { type: Number, default: 0 }
  }
}, {
  timestamps: true
});

// Method to update campaign metrics
campaignSchema.methods.updateMetrics = async function() {
  this.metrics.totalSent = this.targetUsers.filter(u => u.status !== 'pending').length;
  this.metrics.totalClicked = this.targetUsers.filter(u => u.status === 'clicked').length;
  this.metrics.totalReported = this.targetUsers.filter(u => u.status === 'reported').length;
  this.metrics.totalFailed = this.targetUsers.filter(u => u.status === 'failed').length;
  
  if (this.metrics.totalSent > 0) {
    this.metrics.clickRate = (this.metrics.totalClicked / this.metrics.totalSent) * 100;
    this.metrics.reportRate = (this.metrics.totalReported / this.metrics.totalSent) * 100;
    this.metrics.failureRate = (this.metrics.totalFailed / this.metrics.totalSent) * 100;
  }
  
  await this.save();
};

module.exports = mongoose.model('Campaign', campaignSchema);
```

#### Campaign Controller
```javascript
// backend/controllers/campaignController.js
const Campaign = require('../models/Campaign');
const User = require('../models/User');
const emailQueue = require('../queues/emailQueue');

exports.createCampaign = async (req, res) => {
  try {
    const campaign = new Campaign({
      ...req.body,
      organizationId: req.organizationId,
      createdBy: req.userId
    });
    
    await campaign.save();
    
    res.status(201).json(campaign);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.launchCampaign = async (req, res) => {
  try {
    const campaign = await Campaign.findOne({
      _id: req.params.id,
      organizationId: req.organizationId
    }).populate('templateId');
    
    if (!campaign) {
      return res.status(404).json({ error: 'Campaign not found' });
    }
    
    campaign.status = 'active';
    await campaign.save();
    
    // Queue emails for sending
    for (const target of campaign.targetUsers) {
      await emailQueue.add('send-phishing-email', {
        campaignId: campaign._id,
        userId: target.userId,
        template: campaign.templateId
      }, {
        delay: Math.floor(Math.random() * 3600000) // Random delay up to 1 hour
      });
    }
    
    res.json({ message: 'Campaign launched successfully', campaign });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getCampaigns = async (req, res) => {
  try {
    const { page = 1, limit = 10, status, type } = req.query;
    
    const filter = { organizationId: req.organizationId };
    if (status) filter.status = status;
    if (type) filter.type = type;
    
    const campaigns = await Campaign.find(filter)
      .populate('templateId', 'name category')
      .populate('createdBy', 'firstName lastName')
      .sort({ createdAt: -1 })
      .limit(limit * 1)
      .skip((page - 1) * limit);
    
    const count = await Campaign.countDocuments(filter);
    
    res.json({
      campaigns,
      totalPages: Math.ceil(count / limit),
      currentPage: page
    });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getCampaignStats = async (req, res) => {
  try {
    const campaign = await Campaign.findOne({
      _id: req.params.id,
      organizationId: req.organizationId
    }).populate('targetUsers.userId', 'firstName lastName department');
    
    if (!campaign) {
      return res.status(404).json({ error: 'Campaign not found' });
    }
    
    // Calculate additional statistics
    const stats = {
      overview: campaign.metrics,
      timeline: calculateTimeline(campaign),
      departmentBreakdown: calculateDepartmentBreakdown(campaign),
      topRiskyUsers: await getTopRiskyUsers(campaign)
    };
    
    res.json(stats);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

function calculateTimeline(campaign) {
  const timeline = {};
  
  campaign.targetUsers.forEach(target => {
    if (target.clickedAt) {
      const date = target.clickedAt.toISOString().split('T')[0];
      timeline[date] = (timeline[date] || 0) + 1;
    }
  });
  
  return Object.entries(timeline).map(([date, count]) => ({ date, count }));
}

function calculateDepartmentBreakdown(campaign) {
  const breakdown = {};
  
  campaign.targetUsers.forEach(target => {
    if (target.userId && target.userId.department) {
      const dept = target.userId.department;
      if (!breakdown[dept]) {
        breakdown[dept] = { sent: 0, clicked: 0, reported: 0 };
      }
      breakdown[dept].sent++;
      if (target.status === 'clicked') breakdown[dept].clicked++;
      if (target.status === 'reported') breakdown[dept].reported++;
    }
  });
  
  return breakdown;
}

async function getTopRiskyUsers(campaign) {
  const riskyUsers = campaign.targetUsers
    .filter(t => t.status === 'clicked' || t.status === 'failed')
    .map(t => t.userId)
    .filter(Boolean);
  
  return await User.find({ _id: { $in: riskyUsers } })
    .sort({ riskScore: -1 })
    .limit(10)
    .select('firstName lastName department riskScore');
}
```

### Week 7-8: Email Sending & Tracking

#### Email Queue with Bull
```javascript
// backend/queues/emailQueue.js
const Queue = require('bull');
const nodemailer = require('nodemailer');
const Campaign = require('../models/Campaign');
const User = require('../models/User');
const redisClient = require('../config/redis');

const emailQueue = new Queue('email-sending', {
  redis: {
    host: process.env.REDIS_HOST,
    port: process.env.REDIS_PORT
  }
});

// Configure email transporter
const transporter = nodemailer.createTransport({
  host: process.env.SMTP_HOST,
  port: process.env.SMTP_PORT,
  secure: true,
  auth: {
    user: process.env.SMTP_USER,
    pass: process.env.SMTP_PASS
  }
});

// Process email sending jobs
emailQueue.process('send-phishing-email', async (job) => {
  const { campaignId, userId, template } = job.data;
  
  try {
    const user = await User.findById(userId);
    const campaign = await Campaign.findById(campaignId);
    
    if (!user || !campaign) {
      throw new Error('User or campaign not found');
    }
    
    // Generate tracking link
    const trackingId = generateTrackingId();
    const trackingLink = `${process.env.APP_URL}/track/${trackingId}`;
    
    // Store tracking info in Redis
    await redisClient.setex(
      `track:${trackingId}`,
      30 * 24 * 60 * 60, // 30 days
      JSON.stringify({
        campaignId,
        userId,
        type: 'click'
      })
    );
    
    // Personalize email content
    const emailContent = personalizeEmail(template.content.html, user, trackingLink);
    
    // Send email
    await transporter.sendMail({
      from: template.content.from,
      to: user.email,
      subject: template.content.subject,
      html: emailContent,
      text: template.content.text
    });
    
    // Update campaign target user status
    const targetUser = campaign.targetUsers.find(
      t => t.userId.toString() === userId.toString()
    );
    if (targetUser) {
      targetUser.status = 'sent';
      targetUser.sentAt = new Date();
      await campaign.save();
      await campaign.updateMetrics();
    }
    
    console.log(`Email sent to ${user.email} for campaign ${campaignId}`);
    
  } catch (error) {
    console.error('Email sending failed:', error);
    throw error;
  }
});

function generateTrackingId() {
  return require('crypto').randomBytes(16).toString('hex');
}

function personalizeEmail(template, user, trackingLink) {
  return template
    .replace(/{{firstName}}/g, user.firstName)
    .replace(/{{lastName}}/g, user.lastName)
    .replace(/{{email}}/g, user.email)
    .replace(/{{department}}/g, user.department)
    .replace(/{{trackingLink}}/g, trackingLink);
}

module.exports = emailQueue;
```

#### Click Tracking Controller
```javascript
// backend/controllers/trackingController.js
const Campaign = require('../models/Campaign');
const User = require('../models/User');
const redisClient = require('../config/redis');
const io = require('../server').io;

exports.trackClick = async (req, res) => {
  try {
    const { trackingId } = req.params;
    
    // Get tracking info from Redis
    const trackingInfo = await redisClient.get(`track:${trackingId}`);
    
    if (!trackingInfo) {
      return res.status(404).send('Link expired or invalid');
    }
    
    const { campaignId, userId } = JSON.parse(trackingInfo);
    
    // Update campaign
    const campaign = await Campaign.findById(campaignId);
    const targetUser = campaign.targetUsers.find(
      t => t.userId.toString() === userId.toString()
    );
    
    if (targetUser && targetUser.status === 'sent') {
      targetUser.status = 'clicked';
      targetUser.clickedAt = new Date();
      targetUser.ipAddress = req.ip;
      targetUser.userAgent = req.headers['user-agent'];
      
      await campaign.save();
      await campaign.updateMetrics();
      
      // Update user risk score
      const user = await User.findById(userId);
      const newRiskScore = Math.min(user.riskScore + 5, 100);
      await user.updateRiskScore(newRiskScore);
      
      // Emit real-time update
      io.to(`campaign-${campaignId}`).emit('campaign-update', {
        type: 'click',
        userId,
        timestamp: new Date()
      });
      
      // Redirect to landing page
      res.redirect(`/landing/${campaign.landingPage.templateId}`);
    } else {
      res.status(400).send('Already processed');
    }
    
  } catch (error) {
    console.error('Tracking error:', error);
    res.status(500).send('Error processing request');
  }
};

exports.trackReport = async (req, res) => {
  try {
    const { trackingId } = req.body;
    
    const trackingInfo = await redisClient.get(`track:${trackingId}`);
    if (!trackingInfo) {
      return res.status(404).json({ error: 'Invalid tracking ID' });
    }
    
    const { campaignId, userId } = JSON.parse(trackingInfo);
    
    const campaign = await Campaign.findById(campaignId);
    const targetUser = campaign.targetUsers.find(
      t => t.userId.toString() === userId.toString()
    );
    
    if (targetUser) {
      targetUser.status = 'reported';
      targetUser.reportedAt = new Date();
      
      await campaign.save();
      await campaign.updateMetrics();
      
      // Update user risk score (reporting is good!)
      const user = await User.findById(userId);
      const newRiskScore = Math.max(user.riskScore - 3, 0);
      await user.updateRiskScore(newRiskScore);
      
      // Award points
      user.points += 10;
      await user.save();
      
      // Emit real-time update
      io.to(`user-${userId}`).emit('notification', {
        type: 'success',
        message: 'Great job reporting that phishing email! +10 points'
      });
      
      res.json({ message: 'Thank you for reporting!' });
    }
    
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};
```

"""

print("Implementation guide Phase 1 created")
print(f"Length: {len(implementation_guide)} characters")
