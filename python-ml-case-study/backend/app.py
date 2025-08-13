from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_admin import Admin
from flask_admin.contrib.sqla import ModelView
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, jwt_required, get_jwt_identity, create_access_token, create_refresh_token
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import os
import logging
from logging.handlers import RotatingFileHandler

# AI/ML imports
from transformers import pipeline
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import openai
import numpy as np
from PIL import Image
import io
import base64

# Configuration
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'mssql+pyodbc://sa:Password123@localhost:1433/smartnotes?driver=ODBC+Driver+17+for+SQL+Server')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = os.environ.get('JWT_SECRET_KEY', 'your-jwt-secret-key')
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=1)
app.config['JWT_REFRESH_TOKEN_EXPIRES'] = timedelta(days=30)

# Initialize extensions
db = SQLAlchemy(app)
jwt = JWTManager(app)
CORS(app)

# Configure OpenAI
openai.api_key = os.environ.get('OPENAI_API_KEY')

# Configure logging
if not app.debug:
    if not os.path.exists('logs'):
        os.mkdir('logs')
    file_handler = RotatingFileHandler('logs/smartnotes.log', maxBytes=10240, backupCount=10)
    file_handler.setFormatter(logging.Formatter(
        '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
    ))
    file_handler.setLevel(logging.INFO)
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info('Smart Notes startup')

# Database Models
class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default='user')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    notes = db.relationship('Note', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
            'is_active': self.is_active
        }

class Note(db.Model):
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    summary = db.Column(db.Text)
    sentiment_score = db.Column(db.Float)
    sentiment_label = db.Column(db.String(20))
    image_url = db.Column(db.String(500))
    tags = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'title': self.title,
            'content': self.content,
            'summary': self.summary,
            'sentiment_score': self.sentiment_score,
            'sentiment_label': self.sentiment_label,
            'image_url': self.image_url,
            'tags': self.tags,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }

class AIProcessing(db.Model):
    __tablename__ = 'ai_processing'
    
    id = db.Column(db.Integer, primary_key=True)
    note_id = db.Column(db.Integer, db.ForeignKey('notes.id'), nullable=False)
    processing_type = db.Column(db.String(50), nullable=False)
    input_text = db.Column(db.Text)
    output_text = db.Column(db.Text)
    confidence_score = db.Column(db.Float)
    model_used = db.Column(db.String(100))
    processing_time_ms = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# AI/ML Services
class AIService:
    def __init__(self):
        self.sentiment_analyzer = SentimentIntensityAnalyzer()
        self.summarizer = None
        self._initialize_summarizer()
    
    def _initialize_summarizer(self):
        try:
            self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
            app.logger.info("Summarization model loaded successfully")
        except Exception as e:
            app.logger.error(f"Failed to load summarization model: {e}")
            self.summarizer = None
    
    def analyze_sentiment(self, text):
        """Analyze sentiment of text using VADER"""
        try:
            scores = self.sentiment_analyzer.polarity_scores(text)
            
            # Determine sentiment label
            if scores['compound'] >= 0.05:
                label = 'positive'
            elif scores['compound'] <= -0.05:
                label = 'negative'
            else:
                label = 'neutral'
            
            return {
                'compound': scores['compound'],
                'positive': scores['pos'],
                'negative': scores['neg'],
                'neutral': scores['neu'],
                'label': label
            }
        except Exception as e:
            app.logger.error(f"Sentiment analysis error: {e}")
            return None
    
    def summarize_text(self, text, max_length=150):
        """Summarize text using Hugging Face Transformers"""
        try:
            if not self.summarizer:
                return None
            
            if len(text.split()) < 50:
                return text  # Text too short to summarize
            
            summary = self.summarizer(text, max_length=max_length, min_length=30, do_sample=False)
            return summary[0]['summary_text']
        except Exception as e:
            app.logger.error(f"Text summarization error: {e}")
            return None
    
    def enhance_content(self, text, enhancement_type):
        """Enhance content using OpenAI GPT"""
        try:
            if not openai.api_key:
                return None
            
            enhancement_prompts = {
                'creative': "Make this text more creative and engaging while maintaining the original meaning:",
                'professional': "Rewrite this text in a more professional and formal tone:",
                'simple': "Simplify this text to make it easier to understand:",
                'detailed': "Expand this text with more details and examples:"
            }
            
            prompt = enhancement_prompts.get(enhancement_type, enhancement_prompts['creative'])
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful writing assistant."},
                    {"role": "user", "content": f"{prompt}\n\n{text}"}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except Exception as e:
            app.logger.error(f"Content enhancement error: {e}")
            return None

# Initialize AI service
ai_service = AIService()

# Admin interface
admin = Admin(app, name='Smart Notes Admin', template_mode='bootstrap3')
admin.add_view(ModelView(User, db.session))
admin.add_view(ModelView(Note, db.session))
admin.add_view(ModelView(AIProcessing, db.session))

# Routes
@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'database': 'connected' if db.engine.execute('SELECT 1') else 'disconnected',
        'ai_service': 'available' if ai_service.summarizer else 'unavailable'
    })

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ('username', 'email', 'password')):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Check if user already exists
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already exists'}), 409
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 409
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email']
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({
            'message': 'User registered successfully',
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        app.logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not data or not all(k in data for k in ('username', 'password')):
            return jsonify({'error': 'Missing required fields'}), 400
        
        user = User.query.filter_by(username=data['username']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.is_active:
            return jsonify({'error': 'Account is deactivated'}), 403
        
        # Generate JWT tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        app.logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/notes', methods=['GET'])
@jwt_required()
def get_notes():
    """Get all notes for the authenticated user"""
    try:
        user_id = get_jwt_identity()
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        notes = Note.query.filter_by(user_id=user_id).order_by(Note.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'notes': [note.to_dict() for note in notes.items],
            'total': notes.total,
            'pages': notes.pages,
            'current_page': page
        }), 200
        
    except Exception as e:
        app.logger.error(f"Get notes error: {e}")
        return jsonify({'error': 'Failed to retrieve notes'}), 500

@app.route('/api/notes', methods=['POST'])
@jwt_required()
def create_note():
    """Create a new note"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        
        if not data or not data.get('title'):
            return jsonify({'error': 'Title is required'}), 400
        
        # Create note
        note = Note(
            user_id=user_id,
            title=data['title'],
            content=data.get('content', ''),
            tags=data.get('tags', '')
        )
        
        # Analyze sentiment if content is provided
        if note.content:
            sentiment = ai_service.analyze_sentiment(note.content)
            if sentiment:
                note.sentiment_score = sentiment['compound']
                note.sentiment_label = sentiment['label']
        
        db.session.add(note)
        db.session.commit()
        
        return jsonify({
            'message': 'Note created successfully',
            'note': note.to_dict()
        }), 201
        
    except Exception as e:
        app.logger.error(f"Create note error: {e}")
        return jsonify({'error': 'Failed to create note'}), 500

@app.route('/api/notes/<int:note_id>/summarize', methods=['POST'])
@jwt_required()
def summarize_note(note_id):
    """Generate AI summary for a note"""
    try:
        user_id = get_jwt_identity()
        note = Note.query.filter_by(id=note_id, user_id=user_id).first()
        
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        if not note.content:
            return jsonify({'error': 'Note has no content to summarize'}), 400
        
        # Generate summary
        start_time = datetime.utcnow()
        summary = ai_service.summarize_text(note.content)
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        if summary:
            note.summary = summary
            db.session.commit()
            
            # Log AI processing
            ai_log = AIProcessing(
                note_id=note.id,
                processing_type='summarization',
                input_text=note.content[:500],  # First 500 chars
                output_text=summary,
                confidence_score=0.8,  # Placeholder
                model_used='facebook/bart-large-cnn',
                processing_time_ms=processing_time
            )
            db.session.add(ai_log)
            db.session.commit()
            
            return jsonify({
                'message': 'Summary generated successfully',
                'summary': summary,
                'processing_time_ms': processing_time
            }), 200
        else:
            return jsonify({'error': 'Failed to generate summary'}), 500
            
    except Exception as e:
        app.logger.error(f"Summarization error: {e}")
        return jsonify({'error': 'Failed to generate summary'}), 500

@app.route('/api/notes/<int:note_id>/enhance', methods=['POST'])
@jwt_required()
def enhance_note(note_id):
    """Enhance note content using AI"""
    try:
        user_id = get_jwt_identity()
        data = request.get_json()
        enhancement_type = data.get('type', 'creative')
        
        note = Note.query.filter_by(id=note_id, user_id=user_id).first()
        
        if not note:
            return jsonify({'error': 'Note not found'}), 404
        
        if not note.content:
            return jsonify({'error': 'Note has no content to enhance'}), 400
        
        # Enhance content
        start_time = datetime.utcnow()
        enhanced_content = ai_service.enhance_content(note.content, enhancement_type)
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        if enhanced_content:
            # Log AI processing
            ai_log = AIProcessing(
                note_id=note.id,
                processing_type=f'enhancement_{enhancement_type}',
                input_text=note.content[:500],
                output_text=enhanced_content[:500],
                confidence_score=0.7,  # Placeholder
                model_used='gpt-3.5-turbo',
                processing_time_ms=processing_time
            )
            db.session.add(ai_log)
            db.session.commit()
            
            return jsonify({
                'message': 'Content enhanced successfully',
                'enhanced_content': enhanced_content,
                'enhancement_type': enhancement_type,
                'processing_time_ms': processing_time
            }), 200
        else:
            return jsonify({'error': 'Failed to enhance content'}), 500
            
    except Exception as e:
        app.logger.error(f"Content enhancement error: {e}")
        return jsonify({'error': 'Failed to enhance content'}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return jsonify({'error': 'Internal server error'}), 500

# Create database tables
@app.before_first_request
def create_tables():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
