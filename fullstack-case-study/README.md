# Kriyadocs Attendance Tracking System

## Overview
A modern attendance tracking system built with ReactJS frontend and NodeJS backend using Fastify framework. The system tracks employee entry/exit with facial recognition and provides a fun, engaging interface.

## Features
- 📸 **Camera Integration**: Capture attendee images using device camera
- 👤 **Facial Recognition**: Image matching for entry/exit validation
- 🚪 **Smart Entry/Exit**: Automatic logout on next encounter after login
- 🎨 **Modern UI**: Fun and engaging interface with smooth animations
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile
- 🔐 **Authentication**: Secure user management
- 📊 **Real-time Updates**: Live attendance status
- 🐳 **Docker Ready**: Containerized deployment

## Tech Stack

### Frontend
- **ReactJS 18** - Modern React with hooks
- **Vite** - Fast build tool and dev server
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Smooth animations
- **React Webcam** - Camera integration
- **Face-api.js** - Facial recognition

### Backend
- **NodeJS 18** - JavaScript runtime
- **Fastify** - Fast web framework
- **MongoDB** - NoSQL database
- **Redis** - Caching layer
- **JWT** - Authentication
- **Multer** - File upload handling

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Reverse proxy

## Quick Start

### Prerequisites
- Node.js 18+
- Docker & Docker Compose
- MongoDB (or use Docker)
- Redis (or use Docker)

### Local Development

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/attendance-tracking.git
   cd attendance-tracking
   ```

2. **Install dependencies**
   ```bash
   # Backend
   cd backend
   npm install
   
   # Frontend
   cd ../frontend
   npm install
   ```

3. **Set up environment variables**
   ```bash
   # Backend
   cp backend/.env.example backend/.env
   
   # Frontend
   cp frontend/.env.example frontend/.env
   ```

4. **Start services**
   ```bash
   # Start MongoDB and Redis
   docker-compose up -d mongodb redis
   
   # Start backend
   cd backend
   npm run dev
   
   # Start frontend (new terminal)
   cd frontend
   npm run dev
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:3000
   - MongoDB: mongodb://localhost:27017
   - Redis: redis://localhost:6379

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up --build
   ```

2. **Access the application**
   - Frontend: http://localhost:80
   - Backend API: http://localhost:3000

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/logout` - User logout

### Attendance
- `POST /api/attendance/entry` - Record entry
- `POST /api/attendance/exit` - Record exit
- `GET /api/attendance/history` - Get attendance history
- `GET /api/attendance/status` - Get current status

### Users
- `GET /api/users/profile` - Get user profile
- `PUT /api/users/profile` - Update user profile
- `GET /api/users/attendance` - Get user attendance

## Database Schema

### User Collection
```javascript
{
  _id: ObjectId,
  name: String,
  email: String,
  password: String (hashed),
  role: String (admin/user),
  createdAt: Date,
  updatedAt: Date
}
```

### Attendance Collection
```javascript
{
  _id: ObjectId,
  userId: ObjectId,
  type: String (entry/exit),
  timestamp: Date,
  imageUrl: String,
  location: {
    latitude: Number,
    longitude: Number
  },
  device: String,
  confidence: Number
}
```

## Facial Recognition

The system uses **face-api.js** for facial recognition:

1. **Face Detection**: Locates faces in captured images
2. **Face Recognition**: Compares faces using face descriptors
3. **Confidence Scoring**: Provides similarity confidence (0-1)
4. **Threshold Matching**: Configurable confidence threshold

### Configuration
```javascript
// Minimum confidence for face matching
const FACE_MATCH_THRESHOLD = 0.6;

// Face detection options
const faceDetectionOptions = {
  minConfidence: 0.5,
  maxResults: 1
};
```

## Testing

### Unit Tests
```bash
# Backend tests
cd backend
npm run test

# Frontend tests
cd frontend
npm run test
```

### Integration Tests
```bash
# Run all tests
npm run test:integration

# Run specific test suite
npm run test:api
npm run test:e2e
```

### Test Coverage
```bash
# Backend coverage
cd backend
npm run test:coverage

# Frontend coverage
cd frontend
npm run test:coverage
```

## Security Features

- **Password Hashing**: bcrypt with salt rounds
- **JWT Tokens**: Secure authentication
- **Rate Limiting**: API request throttling
- **Input Validation**: Request sanitization
- **CORS**: Cross-origin resource sharing
- **Helmet**: Security headers

## Performance Optimizations

- **Redis Caching**: Frequently accessed data
- **Image Compression**: Optimized image storage
- **Lazy Loading**: Component and route splitting
- **CDN Ready**: Static asset optimization
- **Database Indexing**: Optimized queries

## Monitoring & Logging

- **Winston**: Structured logging
- **Morgan**: HTTP request logging
- **Health Checks**: Application status endpoints
- **Error Tracking**: Centralized error handling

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
NODE_ENV=production
PORT=3000
MONGODB_URI=mongodb://production-mongo:27017/attendance
REDIS_URI=redis://production-redis:6379
JWT_SECRET=your-super-secret-jwt-key
FACE_API_MODELS_PATH=/models
```

## Troubleshooting

### Common Issues

1. **Camera not working**
   - Check browser permissions
   - Ensure HTTPS in production
   - Verify camera device availability

2. **Face recognition errors**
   - Check face-api.js model loading
   - Verify image quality
   - Adjust confidence threshold

3. **Database connection issues**
   - Verify MongoDB service status
   - Check connection string
   - Ensure network connectivity

### Logs
```bash
# View application logs
docker-compose logs -f app

# View database logs
docker-compose logs -f mongodb

# View Redis logs
docker-compose logs -f redis
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is in the **Public Domain**. See [LICENSE.txt](LICENSE.txt) for details.

## Credits

- **Face Recognition**: [face-api.js](https://github.com/justadudewhohacks/face-api.js)
- **UI Components**: [React](https://reactjs.org/)
- **Build Tool**: [Vite](https://vitejs.dev/)
- **Styling**: [Tailwind CSS](https://tailwindcss.com/)

## Support

For support and questions:
- Create an issue on GitHub
- Contact: support@kriyadocs.com
- Documentation: [docs.kriyadocs.com](https://docs.kriyadocs.com)
