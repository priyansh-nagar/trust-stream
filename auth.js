const express = require('express');
const router = express.Router();
const jwt = require('jsonwebtoken');
const { createUser, validateUser, getUserById, getUserByApiKey } = require('../database');

const JWT_SECRET = process.env.JWT_SECRET || 'deepfake-detector-secret-key-2024';

// Generate JWT token
const generateToken = (user) => {
    return jwt.sign(
        { id: user.id, email: user.email, role: user.role },
        JWT_SECRET,
        { expiresIn: '24h' }
    );
};

// Register new user
router.post('/register', async (req, res) => {
    try {
        const { email, password, name, organization } = req.body;
        
        if (!email || !password || !name) {
            return res.status(400).json({ 
                error: 'Email, password, and name are required' 
            });
        }
        
        // Check if user already exists
        const existingUser = getUserByEmail(email);
        if (existingUser) {
            return res.status(400).json({ 
                error: 'User with this email already exists' 
            });
        }
        
        // Create new user
        const user = createUser(email, password, name, organization);
        
        // Generate token
        const token = generateToken(user);
        
        res.status(201).json({
            success: true,
            message: 'User registered successfully',
            token,
            user: {
                id: user.id,
                email: user.email,
                name: user.name,
                organization: user.organization,
                role: user.role,
                apiKey: user.apiKey,
                plan: user.plan
            }
        });
    } catch (error) {
        console.error('Registration error:', error);
        res.status(500).json({ error: 'Registration failed' });
    }
});

// Login user
router.post('/login', async (req, res) => {
    try {
        const { email, password } = req.body;
        
        if (!email || !password) {
            return res.status(400).json({ 
                error: 'Email and password are required' 
            });
        }
        
        const user = validateUser(email, password);
        
        if (!user) {
            return res.status(401).json({ 
                error: 'Invalid email or password' 
            });
        }
        
        // Generate token
        const token = generateToken(user);
        
        res.json({
            success: true,
            message: 'Login successful',
            token,
            user: {
                id: user.id,
                email: user.email,
                name: user.name,
                organization: user.organization,
                role: user.role,
                apiKey: user.apiKey,
                plan: user.plan,
                credits: user.credits
            }
        });
    } catch (error) {
        console.error('Login error:', error);
        res.status(500).json({ error: 'Login failed' });
    }
});

// Verify token
router.get('/verify', (req, res) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.status(401).json({ valid: false });
    }
    
    const token = authHeader.split(' ')[1];
    
    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        const user = getUserById(decoded.id);
        
        if (!user) {
            return res.status(401).json({ valid: false });
        }
        
        res.json({
            valid: true,
            user: {
                id: user.id,
                email: user.email,
                name: user.name,
                organization: user.organization,
                role: user.role,
                apiKey: user.apiKey,
                plan: user.plan,
                credits: user.credits
            }
        });
    } catch (error) {
        res.status(401).json({ valid: false });
    }
});

// Get current user profile
router.get('/profile', (req, res) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.status(401).json({ error: 'Unauthorized' });
    }
    
    const token = authHeader.split(' ')[1];
    
    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        const user = getUserById(decoded.id);
        
        if (!user) {
            return res.status(404).json({ error: 'User not found' });
        }
        
        res.json({
            user: {
                id: user.id,
                email: user.email,
                name: user.name,
                organization: user.organization,
                role: user.role,
                apiKey: user.apiKey,
                plan: user.plan,
                credits: user.credits,
                createdAt: user.created_at
            }
        });
    } catch (error) {
        res.status(401).json({ error: 'Invalid token' });
    }
});

// Get API key (for authenticated users)
router.get('/api-key', (req, res) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.status(401).json({ error: 'Unauthorized' });
    }
    
    const token = authHeader.split(' ')[1];
    
    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        const user = getUserById(decoded.id);
        
        if (!user) {
            return res.status(404).json({ error: 'User not found' });
        }
        
        res.json({
            apiKey: user.apiKey,
            message: 'Keep your API key secure. Do not share it publicly.'
        });
    } catch (error) {
        res.status(401).json({ error: 'Invalid token' });
    }
});

// Helper function to get user by email (since not exported from database)
function getUserByEmail(email) {
    const { db } = require('../database');
    const stmt = db.prepare('SELECT * FROM users WHERE email = ?');
    return stmt.get(email);
}

module.exports = router;
