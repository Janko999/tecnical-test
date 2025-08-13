const fastify = require('fastify')({ logger: true });
const fastifyCors = require('@fastify/cors');
const fastifyJwt = require('@fastify/jwt');
const fastifyMultipart = require('@fastify/multipart');
const fastifyStatic = require('@fastify/static');
const path = require('path');
const mongoose = require('mongoose');
const Redis = require('ioredis');

// Import routes
const authRoutes = require('./routes/auth');
const attendanceRoutes = require('./routes/attendance');
const userRoutes = require('./routes/users');

// Import middleware
const { authenticate } = require('./middleware/auth');
const { rateLimit } = require('./middleware/rateLimit');

// Import services
const { initializeFaceAPI } = require('./services/faceRecognition');
const { initializeRedis } = require('./services/redis');

// Environment variables
require('dotenv').config();

const PORT = process.env.PORT || 3000;
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/attendance';
const REDIS_URI = process.env.REDIS_URI || 'redis://localhost:6379';
const JWT_SECRET = process.env.JWT_SECRET || 'your-super-secret-jwt-key';

// Register plugins
fastify.register(fastifyCors, {
  origin: process.env.FRONTEND_URL || 'http://localhost:5173',
  credentials: true
});

fastify.register(fastifyJwt, {
  secret: JWT_SECRET
});

fastify.register(fastifyMultipart, {
  limits: {
    fileSize: 10 * 1024 * 1024, // 10MB
    files: 1
  }
});

fastify.register(fastifyStatic, {
  root: path.join(__dirname, 'uploads'),
  prefix: '/uploads/'
});

// Register middleware
fastify.addHook('preHandler', rateLimit);

// Register routes
fastify.register(authRoutes, { prefix: '/api/auth' });
fastify.register(attendanceRoutes, { prefix: '/api/attendance' });
fastify.register(userRoutes, { prefix: '/api/users' });

// Health check endpoint
fastify.get('/health', async (request, reply) => {
  return {
    status: 'healthy',
    timestamp: new Date().toISOString(),
    uptime: process.uptime(),
    memory: process.memoryUsage(),
    database: mongoose.connection.readyState === 1 ? 'connected' : 'disconnected',
    redis: fastify.redis?.status === 'ready' ? 'connected' : 'disconnected'
  };
});

// Error handling
fastify.setErrorHandler((error, request, reply) => {
  fastify.log.error(error);
  
  if (error.validation) {
    return reply.status(400).send({
      error: 'Validation Error',
      details: error.validation
    });
  }
  
  if (error.statusCode) {
    return reply.status(error.statusCode).send({
      error: error.message
    });
  }
  
  return reply.status(500).send({
    error: 'Internal Server Error'
  });
});

// Database connection
async function connectDB() {
  try {
    await mongoose.connect(MONGODB_URI, {
      useNewUrlParser: true,
      useUnifiedTopology: true
    });
    fastify.log.info('Connected to MongoDB');
  } catch (error) {
    fastify.log.error('MongoDB connection error:', error);
    process.exit(1);
  }
}

// Redis connection
async function connectRedis() {
  try {
    fastify.redis = new Redis(REDIS_URI);
    
    fastify.redis.on('connect', () => {
      fastify.log.info('Connected to Redis');
    });
    
    fastify.redis.on('error', (error) => {
      fastify.log.error('Redis connection error:', error);
    });
    
    await initializeRedis(fastify.redis);
  } catch (error) {
    fastify.log.error('Redis connection error:', error);
  }
}

// Initialize face recognition
async function initializeFaceRecognition() {
  try {
    await initializeFaceAPI();
    fastify.log.info('Face recognition initialized');
  } catch (error) {
    fastify.log.error('Face recognition initialization error:', error);
  }
}

// Graceful shutdown
async function gracefulShutdown() {
  fastify.log.info('Shutting down gracefully...');
  
  try {
    await fastify.close();
    await mongoose.connection.close();
    if (fastify.redis) {
      await fastify.redis.quit();
    }
    process.exit(0);
  } catch (error) {
    fastify.log.error('Error during shutdown:', error);
    process.exit(1);
  }
}

// Start server
async function start() {
  try {
    // Connect to databases
    await connectDB();
    await connectRedis();
    
    // Initialize face recognition
    await initializeFaceRecognition();
    
    // Start server
    await fastify.listen({ port: PORT, host: '0.0.0.0' });
    fastify.log.info(`Server listening on port ${PORT}`);
    
    // Graceful shutdown handlers
    process.on('SIGTERM', gracefulShutdown);
    process.on('SIGINT', gracefulShutdown);
    
  } catch (error) {
    fastify.log.error('Error starting server:', error);
    process.exit(1);
  }
}

// Handle uncaught exceptions
process.on('uncaughtException', (error) => {
  fastify.log.error('Uncaught Exception:', error);
  gracefulShutdown();
});

process.on('unhandledRejection', (reason, promise) => {
  fastify.log.error('Unhandled Rejection at:', promise, 'reason:', reason);
  gracefulShutdown();
});

// Start the server
start();
