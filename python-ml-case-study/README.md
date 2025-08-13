# Kriyadocs Smart Notes - AI-Powered Note Management System

## Overview
A production-ready Smart Notes solution with AI/ML integration for automatic summarization, sentiment analysis, and creative content enhancement. Built with Python Flask backend, Vue.js frontend, and Microsoft SQL Server Express database.

## Features
- 📝 **Smart Note Management**: CRUD operations with AI-powered enhancements
- 🤖 **AI Integration**: Automatic summarization using Hugging Face Transformers
- 🎨 **Creative Enhancement**: AI-generated images and sentiment analysis
- 🔐 **Secure Authentication**: JWT-based authentication with role-based access
- 💾 **Database Storage**: Microsoft SQL Server Express with optimized queries
- 🌐 **Modern Web UI**: Vue.js SPA with responsive design
- 📊 **Admin Dashboard**: Comprehensive note and user management
- 🚀 **Production Ready**: Docker deployment with monitoring

## Tech Stack

### Backend (Python)
- **Flask 2.3** - Modern Python web framework
- **SQLAlchemy** - Database ORM and migrations
- **PyODBC** - SQL Server connectivity
- **JWT** - JSON Web Token authentication
- **bcrypt** - Password hashing
- **Flask-Admin** - Admin interface
- **Pydantic** - Data validation

### AI/ML Integration
- **Hugging Face Transformers** - State-of-the-art NLP models
- **OpenAI API** - GPT models for content generation
- **Sentence Transformers** - Text similarity and summarization
- **Pillow** - Image processing
- **NumPy** - Numerical computations

### Frontend (Vue.js)
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Vue Router** - Client-side routing
- **Pinia** - State management
- **Axios** - HTTP client

### Database
- **Microsoft SQL Server Express** - Relational database
- **Redis** - Caching layer
- **Alembic** - Database migrations

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy
- **Prometheus** - Metrics collection
- **Grafana** - Monitoring dashboards

## Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose
- Microsoft SQL Server Express (or use Docker)
- Redis (or use Docker)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/smart-notes.git
   cd smart-notes
   ```

2. **Set up Python environment**
   ```bash
   # Create virtual environment
   python -m venv venv
   
   # Activate virtual environment
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   
   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Set up Node.js environment**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **Configure environment variables**
   ```bash
   # Backend
   cp backend/.env.example backend/.env
   
   # Frontend
   cp frontend/.env.example frontend/.env
   ```

5. **Start services**
   ```bash
   # Start database and Redis
   docker-compose up -d sqlserver redis
   
   # Start backend
   cd backend
   python app.py
   
   # Start frontend (new terminal)
   cd frontend
   npm run dev
   ```

6. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:5000
   - Admin UI: http://localhost:5000/admin
   - SQL Server: localhost:1433
   - Redis: localhost:6379

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Frontend: http://localhost:80
   - Backend API: http://localhost:5000
   - Admin UI: http://localhost:5000/admin

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout
- `POST /api/auth/refresh` - Refresh JWT token

### Notes
- `POST /api/notes` - Create new note
- `GET /api/notes` - Get all notes (with pagination)
- `GET /api/notes/{id}` - Get specific note
- `PUT /api/notes/{id}` - Update note
- `DELETE /api/notes/{id}` - Delete note
- `POST /api/notes/{id}/summarize` - Generate AI summary
- `POST /api/notes/{id}/enhance` - AI content enhancement

### Users
- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile
- `GET /api/users/notes` - Get user's notes
- `GET /api/users/stats` - Get user statistics

### Admin
- `GET /api/admin/users` - Get all users (admin only)
- `PUT /api/admin/users/{id}` - Update user (admin only)
- `DELETE /api/admin/users/{id}` - Delete user (admin only)
- `GET /api/admin/stats` - System statistics

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT IDENTITY(1,1) PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) DEFAULT 'user',
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    is_active BIT DEFAULT 1
);
```

### Notes Table
```sql
CREATE TABLE notes (
    id INT IDENTITY(1,1) PRIMARY KEY,
    user_id INT NOT NULL,
    title VARCHAR(200) NOT NULL,
    content TEXT,
    summary TEXT,
    sentiment_score FLOAT,
    sentiment_label VARCHAR(20),
    image_url VARCHAR(500),
    tags NVARCHAR(MAX),
    created_at DATETIME2 DEFAULT GETDATE(),
    updated_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (user_id) REFERENCES users(id)
);
```

### AI_Processing Table
```sql
CREATE TABLE ai_processing (
    id INT IDENTITY(1,1) PRIMARY KEY,
    note_id INT NOT NULL,
    processing_type VARCHAR(50) NOT NULL,
    input_text TEXT,
    output_text TEXT,
    confidence_score FLOAT,
    model_used VARCHAR(100),
    processing_time_ms INT,
    created_at DATETIME2 DEFAULT GETDATE(),
    FOREIGN KEY (note_id) REFERENCES notes(id)
);
```

## AI/ML Integration

### Text Summarization
The system uses **Hugging Face Transformers** for automatic text summarization:

```python
from transformers import pipeline

def summarize_text(text, max_length=150):
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
    summary = summarizer(text, max_length=max_length, min_length=30)
    return summary[0]['summary_text']
```

### Sentiment Analysis
Sentiment analysis using **VADER** and **Transformers**:

```python
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

def analyze_sentiment(text):
    analyzer = SentimentIntensityAnalyzer()
    scores = analyzer.polarity_scores(text)
    return {
        'compound': scores['compound'],
        'positive': scores['pos'],
        'negative': scores['neg'],
        'neutral': scores['neu']
    }
```

### Content Enhancement
AI-powered content enhancement using **OpenAI GPT**:

```python
import openai

def enhance_content(text, enhancement_type):
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": f"Enhance this text for {enhancement_type}"},
            {"role": "user", "content": text}
        ]
    )
    return response.choices[0].message.content
```

## Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Authentication**: Secure token-based auth
- **Role-Based Access**: Admin and user permissions
- **Input Validation**: Pydantic schema validation
- **SQL Injection Protection**: Parameterized queries
- **CORS Configuration**: Cross-origin security
- **Rate Limiting**: API request throttling

## Performance Optimizations

- **Database Indexing**: Optimized query performance
- **Redis Caching**: Frequently accessed data
- **Connection Pooling**: Database connection management
- **Lazy Loading**: Component and route splitting
- **Image Optimization**: Compressed image storage
- **CDN Ready**: Static asset optimization

## Testing

### Backend Tests
```bash
# Run all tests
cd backend
python -m pytest

# Run with coverage
python -m pytest --cov=app --cov-report=html

# Run specific test file
python -m pytest tests/test_notes.py

# Run integration tests
python -m pytest tests/integration/
```

### Frontend Tests
```bash
# Run unit tests
cd frontend
npm run test

# Run with coverage
npm run test:coverage

# Run E2E tests
npm run test:e2e
```

### API Testing
```bash
# Test with curl
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test123"}'

# Test with Postman
# Import the Postman collection from docs/postman/
```

## Deployment

### Production Environment
```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Deploy to production
docker-compose -f docker-compose.prod.yml up -d
```

### Environment Variables
```bash
# Production
FLASK_ENV=production
FLASK_DEBUG=0
DATABASE_URL=mssql+pyodbc://user:pass@server:1433/database
REDIS_URL=redis://redis:6379
JWT_SECRET_KEY=your-super-secret-jwt-key
OPENAI_API_KEY=your-openai-api-key
HUGGINGFACE_TOKEN=your-huggingface-token
```

### AWS Deployment with Ansible
```bash
# Run deployment playbook
ansible-playbook -i inventory.ini playbooks/deploy.yml

# Run Jenkins pipeline
./jenkins/deploy.sh
```

## Monitoring & Observability

- **Health Checks**: Application status endpoints
- **Metrics Collection**: Prometheus integration
- **Logging**: Structured logging with Winston
- **Error Tracking**: Centralized error handling
- **Performance Monitoring**: Response time tracking
- **Database Monitoring**: Query performance analysis

## Troubleshooting

### Common Issues

1. **Database Connection**
   - Verify SQL Server service status
   - Check connection string format
   - Ensure network connectivity

2. **AI Model Loading**
   - Check Hugging Face token
   - Verify model download paths
   - Monitor memory usage

3. **Authentication Errors**
   - Verify JWT secret key
   - Check token expiration
   - Validate user permissions

### Logs
```bash
# View application logs
docker-compose logs -f backend

# View database logs
docker-compose logs -f sqlserver

# View frontend logs
docker-compose logs -f frontend
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

## Credits

- **AI Models**: [Hugging Face](https://huggingface.co/)
- **OpenAI**: [GPT Models](https://openai.com/)
- **Vue.js**: [Progressive Framework](https://vuejs.org/)
- **Flask**: [Python Web Framework](https://flask.palletsprojects.com/)

## Support

For support and questions:
- Create an issue on GitHub
- Contact: support@kriyadocs.com
- Documentation: [docs.kriyadocs.com](https://docs.kriyadocs.com)

## AI/ML Tools Used

- **Hugging Face Transformers**: Text summarization and classification
- **OpenAI GPT**: Content generation and enhancement
- **VADER Sentiment**: Sentiment analysis
- **Sentence Transformers**: Text similarity and embeddings
- **Pillow**: Image processing and manipulation

## Development Tools

- **Copilot**: AI-powered code completion
- **ChatGPT**: Code review and optimization
- **GitHub Copilot**: Intelligent code suggestions
- **VS Code Extensions**: Python and Vue.js development
