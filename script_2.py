
# Create ML service implementation guide

ml_implementation = """
# ML MICROSERVICE IMPLEMENTATION GUIDE

## Python Flask ML Service Architecture

### Project Structure
```
ml-service/
├── app.py
├── requirements.txt
├── config.py
├── models/
│   ├── __init__.py
│   ├── phishing_detector.py
│   ├── nlp_processor.py
│   └── url_analyzer.py
├── services/
│   ├── __init__.py
│   ├── email_analysis.py
│   ├── threat_intelligence.py
│   └── feature_extraction.py
├── utils/
│   ├── __init__.py
│   ├── preprocessing.py
│   └── explainability.py
├── data/
│   ├── models/
│   │   ├── rf_classifier.pkl
│   │   ├── lstm_model.h5
│   │   └── vectorizer.pkl
│   └── datasets/
│       ├── phishing_emails.csv
│       └── legitimate_emails.csv
└── tests/
    └── test_api.py
```

### Requirements.txt
```
flask==3.0.0
flask-cors==4.0.0
scikit-learn==1.3.2
tensorflow==2.15.0
nltk==3.8.1
spacy==3.7.2
beautifulsoup4==4.12.2
email-parser==0.1.0
pandas==2.1.4
numpy==1.26.2
requests==2.31.0
transformers==4.36.0
torch==2.1.1
shap==0.43.0
lime==0.2.0.1
tldextract==5.1.1
python-whois==0.8.0
celery==5.3.4
redis==5.0.1
gunicorn==21.2.0
python-dotenv==1.0.0
```

### Main Flask Application
```python
# app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
from services.email_analysis import EmailAnalysisService
from services.threat_intelligence import ThreatIntelService
from models.phishing_detector import PhishingDetector
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize services
email_service = EmailAnalysisService()
threat_intel = ThreatIntelService()
detector = PhishingDetector()

# Load ML models on startup
@app.before_first_request
def load_models():
    logger.info("Loading ML models...")
    detector.load_models()
    logger.info("Models loaded successfully")

@app.route('/ml/v1/analyze-email', methods=['POST'])
def analyze_email():
    try:
        data = request.json
        email_content = data.get('email_content')
        sender = data.get('sender')
        subject = data.get('subject')
        headers = data.get('headers', {})
        
        if not email_content or not sender or not subject:
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Perform analysis
        result = email_service.analyze(
            email_content=email_content,
            sender=sender,
            subject=subject,
            headers=headers
        )
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error analyzing email: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ml/v1/analyze-url', methods=['POST'])
def analyze_url():
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        result = email_service.analyze_url(url)
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error analyzing URL: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ml/v1/threat-score', methods=['POST'])
def calculate_threat_score():
    try:
        data = request.json
        features = data.get('features')
        
        if not features:
            return jsonify({'error': 'Features are required'}), 400
        
        score, classification = detector.predict(features)
        
        return jsonify({
            'threat_score': float(score),
            'classification': classification,
            'confidence': float(detector.get_confidence())
        }), 200
        
    except Exception as e:
        logger.error(f"Error calculating threat score: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ml/v1/extract-features', methods=['POST'])
def extract_features():
    try:
        data = request.json
        email_data = data.get('email_data')
        
        features = email_service.extract_features(email_data)
        
        return jsonify({'features': features}), 200
        
    except Exception as e:
        logger.error(f"Error extracting features: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ml/v1/model-info', methods=['GET'])
def get_model_info():
    try:
        info = detector.get_model_info()
        return jsonify(info), 200
    except Exception as e:
        logger.error(f"Error getting model info: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/ml/v1/feedback', methods=['POST'])
def submit_feedback():
    try:
        data = request.json
        email_id = data.get('email_id')
        is_phishing = data.get('is_phishing')
        features = data.get('features')
        
        # Store feedback for model retraining
        detector.store_feedback(email_id, is_phishing, features)
        
        return jsonify({'message': 'Feedback received'}), 200
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001, debug=False)
```

### Phishing Detection Model
```python
# models/phishing_detector.py
import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from tensorflow.keras.models import load_model as keras_load_model
import logging

logger = logging.getLogger(__name__)

class PhishingDetector:
    def __init__(self):
        self.rf_model = None
        self.lstm_model = None
        self.scaler = None
        self.vectorizer = None
        self.feature_names = []
        self.model_version = "1.0.0"
        
    def load_models(self):
        try:
            # Load Random Forest model
            with open('data/models/rf_classifier.pkl', 'rb') as f:
                self.rf_model = pickle.load(f)
            logger.info("Random Forest model loaded")
            
            # Load LSTM model
            self.lstm_model = keras_load_model('data/models/lstm_model.h5')
            logger.info("LSTM model loaded")
            
            # Load scaler and vectorizer
            with open('data/models/scaler.pkl', 'rb') as f:
                self.scaler = pickle.load(f)
            
            with open('data/models/vectorizer.pkl', 'rb') as f:
                self.vectorizer = pickle.load(f)
            
            logger.info("Preprocessing tools loaded")
            
        except Exception as e:
            logger.error(f"Error loading models: {str(e)}")
            raise
    
    def predict(self, features):
        if not self.rf_model or not self.lstm_model:
            raise Exception("Models not loaded")
        
        try:
            # Prepare features
            feature_array = np.array(features).reshape(1, -1)
            scaled_features = self.scaler.transform(feature_array)
            
            # Get predictions from both models
            rf_prob = self.rf_model.predict_proba(scaled_features)[0]
            
            # For LSTM, we need text features
            # This is simplified; actual implementation would need text
            lstm_prob = np.array([0.3, 0.7])  # Placeholder
            
            # Ensemble: Average probabilities
            ensemble_prob = (rf_prob + lstm_prob) / 2
            
            # Calculate threat score (0-100)
            threat_score = ensemble_prob[1] * 100
            
            # Classify
            if threat_score >= 80:
                classification = 'phishing'
            elif threat_score >= 50:
                classification = 'suspicious'
            else:
                classification = 'safe'
            
            self.last_confidence = max(ensemble_prob)
            
            return threat_score, classification
            
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise
    
    def get_confidence(self):
        return self.last_confidence if hasattr(self, 'last_confidence') else 0.0
    
    def get_feature_importance(self, features):
        if not self.rf_model:
            return []
        
        importances = self.rf_model.feature_importances_
        feature_importance = [
            {
                'feature': name,
                'importance': float(imp),
                'value': float(val)
            }
            for name, imp, val in zip(self.feature_names, importances, features)
        ]
        
        return sorted(feature_importance, key=lambda x: x['importance'], reverse=True)
    
    def get_model_info(self):
        return {
            'model_version': self.model_version,
            'models': ['Random Forest', 'LSTM'],
            'features_count': len(self.feature_names) if self.feature_names else 0,
            'is_loaded': self.rf_model is not None and self.lstm_model is not None
        }
    
    def store_feedback(self, email_id, is_phishing, features):
        # Store feedback for future retraining
        # In production, this would write to a database or file
        logger.info(f"Feedback stored for email {email_id}: is_phishing={is_phishing}")
        pass
```

### Email Analysis Service
```python
# services/email_analysis.py
import re
import tldextract
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
from models.phishing_detector import PhishingDetector
from services.threat_intelligence import ThreatIntelService
from utils.preprocessing import EmailPreprocessor
from utils.explainability import ExplainableAI
import logging

logger = logging.getLogger(__name__)

class EmailAnalysisService:
    def __init__(self):
        self.detector = PhishingDetector()
        self.threat_intel = ThreatIntelService()
        self.preprocessor = EmailPreprocessor()
        self.explainer = ExplainableAI()
        
        # Download NLTK data
        try:
            nltk.download('vader_lexicon', quiet=True)
            self.sentiment_analyzer = SentimentIntensityAnalyzer()
        except:
            logger.warning("Failed to initialize sentiment analyzer")
    
    def analyze(self, email_content, sender, subject, headers):
        try:
            # Extract features
            features = self.extract_features({
                'content': email_content,
                'sender': sender,
                'subject': subject,
                'headers': headers
            })
            
            # Get threat score
            threat_score, classification = self.detector.predict(features['numerical'])
            
            # Get threat intelligence
            threat_intel_data = self._get_threat_intel(features, sender)
            
            # Generate explanations
            explanations = self.explainer.generate_explanations(
                features,
                threat_score,
                classification
            )
            
            result = {
                'threat_score': float(threat_score),
                'classification': classification,
                'confidence': float(self.detector.get_confidence()),
                'model_version': self.detector.model_version,
                'features': features,
                'threat_intelligence': threat_intel_data,
                'explanations': explanations,
                'suspicious_indicators': self._identify_indicators(features)
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Analysis error: {str(e)}")
            raise
    
    def extract_features(self, email_data):
        content = email_data.get('content', '')
        sender = email_data.get('sender', '')
        subject = email_data.get('subject', '')
        
        # Parse HTML
        soup = BeautifulSoup(content, 'html.parser')
        text_content = soup.get_text()
        
        # Extract URLs
        urls = self._extract_urls(content)
        
        # Calculate features
        features = {
            'numerical': [
                len(urls),                           # number_of_urls
                self._count_suspicious_words(text_content),  # suspicious_words_count
                len(text_content),                   # content_length
                len(subject),                        # subject_length
                self._check_urgency(text_content),   # urgency_score
                self._analyze_sentiment(text_content),  # sentiment_score
                self._check_spoofed_domain(sender),  # is_spoofed
                len(re.findall(r'\\$|\\£|\\€', text_content)),  # money_references
                len(re.findall(r'click|verify|confirm|update|suspend', text_content.lower())),  # action_words
                1 if any(ext in urls[0] if urls else '' for ext in ['.exe', '.zip', '.rar']) else 0,  # has_suspicious_attachment
            ],
            'urls': urls,
            'text': text_content,
            'subject': subject,
            'sender': sender
        }
        
        return features
    
    def _extract_urls(self, content):
        url_pattern = r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+'
        return re.findall(url_pattern, content)
    
    def _count_suspicious_words(self, text):
        suspicious_words = [
            'urgent', 'immediate', 'verify', 'suspend', 'limited time',
            'account', 'security', 'update', 'confirm', 'click here',
            'winner', 'congratulations', 'prize', 'free', 'act now'
        ]
        count = sum(1 for word in suspicious_words if word in text.lower())
        return count
    
    def _check_urgency(self, text):
        urgency_words = ['urgent', 'immediate', 'asap', 'now', 'today', 'expire']
        urgency_count = sum(1 for word in urgency_words if word in text.lower())
        return min(urgency_count / len(urgency_words), 1.0) * 10
    
    def _analyze_sentiment(self, text):
        try:
            scores = self.sentiment_analyzer.polarity_scores(text)
            return scores['compound']
        except:
            return 0.0
    
    def _check_spoofed_domain(self, sender):
        # Check for common spoofing patterns
        spoofed_indicators = ['paypal', 'amazon', 'microsoft', 'apple', 'google']
        sender_lower = sender.lower()
        
        for indicator in spoofed_indicators:
            if indicator in sender_lower:
                # Check if it's actually the legitimate domain
                domain = sender.split('@')[1] if '@' in sender else ''
                if domain and indicator not in domain.split('.')[0]:
                    return 1
        return 0
    
    def analyze_url(self, url):
        try:
            parsed = urlparse(url)
            extracted = tldextract.extract(url)
            
            features = {
                'has_ip': bool(re.match(r'^\\d+\\.\\d+\\.\\d+\\.\\d+$', parsed.netloc)),
                'url_length': len(url),
                'has_https': parsed.scheme == 'https',
                'subdomain_count': len(extracted.subdomain.split('.')) if extracted.subdomain else 0,
                'domain_age': self._check_domain_age(extracted.domain),
                'suspicious_tld': extracted.suffix in ['tk', 'ml', 'ga', 'cf', 'gq']
            }
            
            # Calculate risk score
            risk_score = self._calculate_url_risk(features)
            
            return {
                'url': url,
                'risk_score': risk_score,
                'features': features,
                'is_safe': risk_score < 50
            }
            
        except Exception as e:
            logger.error(f"URL analysis error: {str(e)}")
            return {'error': str(e)}
    
    def _check_domain_age(self, domain):
        # Simplified; in production, use whois lookup
        return 365  # days
    
    def _calculate_url_risk(self, features):
        score = 0
        
        if features['has_ip']:
            score += 30
        if not features['has_https']:
            score += 20
        if features['subdomain_count'] > 2:
            score += 15
        if features['suspicious_tld']:
            score += 25
        if features['url_length'] > 75:
            score += 10
        
        return min(score, 100)
    
    def _get_threat_intel(self, features, sender):
        urls = features.get('urls', [])
        domain = sender.split('@')[1] if '@' in sender else ''
        
        threat_data = {
            'domain_reputation': self.threat_intel.check_domain_reputation(domain),
            'url_reputation': [self.threat_intel.check_url(url) for url in urls[:3]],
            'known_indicators': []
        }
        
        return threat_data
    
    def _identify_indicators(self, features):
        indicators = []
        
        if features['numerical'][0] > 5:  # many URLs
            indicators.append({
                'type': 'suspicious_links',
                'severity': 'high',
                'description': 'Email contains multiple links'
            })
        
        if features['numerical'][4] > 7:  # high urgency
            indicators.append({
                'type': 'urgency',
                'severity': 'medium',
                'description': 'Email uses urgent language to pressure action'
            })
        
        if features['numerical'][6]:  # spoofed domain
            indicators.append({
                'type': 'spoofed_sender',
                'severity': 'critical',
                'description': 'Sender domain appears to be spoofed'
            })
        
        return indicators
```

### Threat Intelligence Service
```python
# services/threat_intelligence.py
import requests
import logging
from functools import lru_cache

logger = logging.getLogger(__name__)

class ThreatIntelService:
    def __init__(self):
        self.virustotal_api_key = os.getenv('VIRUSTOTAL_API_KEY')
        self.abuseipdb_api_key = os.getenv('ABUSEIPDB_API_KEY')
    
    @lru_cache(maxsize=1000)
    def check_domain_reputation(self, domain):
        try:
            # Simplified; in production, call real APIs
            reputation = {
                'domain': domain,
                'score': 50,  # 0-100, higher is worse
                'category': 'unknown',
                'last_seen': None,
                'sources': []
            }
            
            return reputation
            
        except Exception as e:
            logger.error(f"Domain reputation check error: {str(e)}")
            return {'error': str(e)}
    
    @lru_cache(maxsize=1000)
    def check_url(self, url):
        try:
            # In production, integrate with VirusTotal, URLhaus, etc.
            result = {
                'url': url,
                'malicious': False,
                'detections': 0,
                'scanned_at': None
            }
            
            return result
            
        except Exception as e:
            logger.error(f"URL check error: {str(e)}")
            return {'error': str(e)}
    
    def check_file_hash(self, file_hash):
        try:
            # Check file reputation using hash
            return {
                'hash': file_hash,
                'malicious': False,
                'detections': 0
            }
        except Exception as e:
            logger.error(f"File hash check error: {str(e)}")
            return {'error': str(e)}
```

### Explainable AI Utility
```python
# utils/explainability.py
import shap
import numpy as np

class ExplainableAI:
    def __init__(self):
        self.feature_names = [
            'Number of URLs',
            'Suspicious Words Count',
            'Content Length',
            'Subject Length',
            'Urgency Score',
            'Sentiment Score',
            'Spoofed Domain',
            'Money References',
            'Action Words',
            'Suspicious Attachment'
        ]
    
    def generate_explanations(self, features, threat_score, classification):
        try:
            explanations = []
            numerical_features = features['numerical']
            
            # Generate human-readable explanations
            if numerical_features[0] > 5:
                explanations.append({
                    'indicator': 'Multiple Links',
                    'importance': 0.8,
                    'description': f'Email contains {int(numerical_features[0])} links, which is suspicious'
                })
            
            if numerical_features[4] > 7:
                explanations.append({
                    'indicator': 'Urgent Language',
                    'importance': 0.7,
                    'description': 'Email uses urgent language to create pressure'
                })
            
            if numerical_features[6] == 1:
                explanations.append({
                    'indicator': 'Spoofed Sender',
                    'importance': 0.9,
                    'description': 'Sender domain appears to be impersonating a known company'
                })
            
            if numerical_features[8] > 5:
                explanations.append({
                    'indicator': 'Action Words',
                    'importance': 0.6,
                    'description': f'Found {int(numerical_features[8])} action-oriented words typical of phishing'
                })
            
            return sorted(explanations, key=lambda x: x['importance'], reverse=True)
            
        except Exception as e:
            return []
```

### Docker Configuration for ML Service
```dockerfile
# Dockerfile
FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    build-essential \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Download NLTK data
RUN python -c "import nltk; nltk.download('vader_lexicon'); nltk.download('punkt')"

# Copy application
COPY . .

# Expose port
EXPOSE 5001

# Run with gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5001", "--workers", "4", "--timeout", "120", "app:app"]
```

"""

print("ML implementation guide created")
print(f"Length: {len(ml_implementation)} characters")
