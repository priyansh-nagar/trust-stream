const Database = require('better-sqlite3');
const path = require('path');
const bcrypt = require('bcryptjs');
const { v4: uuidv4 } = require('uuid');

const dbPath = path.join(__dirname, '../../data/deepfake_detector.db');

// Ensure data directory exists
const fs = require('fs');
const dataDir = path.dirname(dbPath);
if (!fs.existsSync(dataDir)) {
    fs.mkdirSync(dataDir, { recursive: true });
}

const db = new Database(dbPath);

// Enable foreign keys
db.pragma('foreign_keys = ON');

// Create tables
db.exec(`
    -- Users table
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        name TEXT NOT NULL,
        organization TEXT,
        role TEXT DEFAULT 'user',
        api_key TEXT UNIQUE,
        plan TEXT DEFAULT 'free',
        credits INTEGER DEFAULT 100,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    -- Analyses table
    CREATE TABLE IF NOT EXISTS analyses (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        file_name TEXT NOT NULL,
        file_type TEXT NOT NULL,
        file_path TEXT,
        file_size INTEGER,
        analysis_type TEXT DEFAULT 'image',
        result TEXT,
        confidence_score REAL,
        authentic_score REAL,
        synthetic_score REAL,
        manipulation_score REAL,
        artifacts_detected TEXT,
        metadata TEXT,
        processing_time INTEGER,
        status TEXT DEFAULT 'pending',
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    );

    -- Organizations table
    CREATE TABLE IF NOT EXISTS organizations (
        id TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        domain TEXT,
        plan TEXT DEFAULT 'business',
        max_users INTEGER DEFAULT 10,
        max_analyses INTEGER DEFAULT 1000,
        current_analyses INTEGER DEFAULT 0,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    -- Organization members
    CREATE TABLE IF NOT EXISTS organization_members (
        id TEXT PRIMARY KEY,
        organization_id TEXT,
        user_id TEXT,
        role TEXT DEFAULT 'member',
        joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (organization_id) REFERENCES organizations(id),
        FOREIGN KEY (user_id) REFERENCES users(id)
    );

    -- API usage logs
    CREATE TABLE IF NOT EXISTS api_usage (
        id TEXT PRIMARY KEY,
        api_key TEXT,
        endpoint TEXT,
        request_data TEXT,
        response_status INTEGER,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    );

    -- Saved reports
    CREATE TABLE IF NOT EXISTS reports (
        id TEXT PRIMARY KEY,
        user_id TEXT,
        analysis_id TEXT,
        report_type TEXT DEFAULT 'summary',
        file_path TEXT,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (analysis_id) REFERENCES analyses(id)
    );

    -- Create indexes
    CREATE INDEX IF NOT EXISTS idx_analyses_user_id ON analyses(user_id);
    CREATE INDEX IF NOT EXISTS idx_analyses_created_at ON analyses(created_at);
    CREATE INDEX IF NOT EXISTS idx_api_usage_api_key ON api_usage(api_key);
    CREATE INDEX IF NOT EXISTS idx_api_usage_created_at ON api_usage(created_at);
`);

// Helper functions
const generateApiKey = () => {
    return 'df_' + uuidv4().replace(/-/g, '') + '_' + Date.now().toString(36);
};

// User operations
const createUser = (email, password, name, organization = null) => {
    const hashedPassword = bcrypt.hashSync(password, 10);
    const id = uuidv4();
    const apiKey = generateApiKey();
    
    const stmt = db.prepare(`
        INSERT INTO users (id, email, password, name, organization, api_key)
        VALUES (?, ?, ?, ?, ?, ?)
    `);
    
    stmt.run(id, email, hashedPassword, name, organization, apiKey);
    return { id, email, name, organization, apiKey };
};

const validateUser = (email, password) => {
    const stmt = db.prepare('SELECT * FROM users WHERE email = ?');
    const user = stmt.get(email);
    
    if (user && bcrypt.compareSync(password, user.password)) {
        const { password: _, ...userWithoutPassword } = user;
        return userWithoutPassword;
    }
    return null;
};

const getUserByApiKey = (apiKey) => {
    const stmt = db.prepare('SELECT * FROM users WHERE api_key = ?');
    return stmt.get(apiKey);
};

const getUserById = (id) => {
    const stmt = db.prepare('SELECT * FROM users WHERE id = ?');
    const user = stmt.get(id);
    if (user) {
        const { password: _, ...userWithoutPassword } = user;
        return userWithoutPassword;
    }
    return null;
};

// Analysis operations
const createAnalysis = (data) => {
    const id = uuidv4();
    const stmt = db.prepare(`
        INSERT INTO analyses (id, user_id, file_name, file_type, file_path, file_size, analysis_type)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    `);
    
    stmt.run(id, data.userId, data.fileName, data.fileType, data.filePath, data.fileSize, data.analysisType || 'image');
    return id;
};

const updateAnalysis = (id, data) => {
    const stmt = db.prepare(`
        UPDATE analyses SET
            result = ?,
            confidence_score = ?,
            authentic_score = ?,
            synthetic_score = ?,
            manipulation_score = ?,
            artifacts_detected = ?,
            metadata = ?,
            processing_time = ?,
            status = ?
        WHERE id = ?
    `);
    
    stmt.run(
        data.result,
        data.confidenceScore,
        data.authenticScore,
        data.syntheticScore,
        data.manipulationScore,
        data.artifactsDetected,
        data.metadata,
        data.processingTime,
        data.status || 'completed',
        id
    );
};

const getAnalysisById = (id) => {
    const stmt = db.prepare('SELECT * FROM analyses WHERE id = ?');
    return stmt.get(id);
};

const getUserAnalyses = (userId, limit = 50, offset = 0) => {
    const stmt = db.prepare(`
        SELECT * FROM analyses WHERE user_id = ? 
        ORDER BY created_at DESC 
        LIMIT ? OFFSET ?
    `);
    return stmt.all(userId, limit, offset);
};

const getRecentAnalyses = (limit = 10) => {
    const stmt = db.prepare(`
        SELECT * FROM analyses 
        ORDER BY created_at DESC 
        LIMIT ?
    `);
    return stmt.all(limit);
};

// API usage logging
const logApiUsage = (apiKey, endpoint, requestData, responseStatus) => {
    const id = uuidv4();
    const stmt = db.prepare(`
        INSERT INTO api_usage (id, api_key, endpoint, request_data, response_status)
        VALUES (?, ?, ?, ?, ?)
    `);
    stmt.run(id, apiKey, endpoint, JSON.stringify(requestData), responseStatus);
};

// Statistics
const getStatistics = () => {
    const totalAnalyses = db.prepare('SELECT COUNT(*) as count FROM analyses').get();
    const todayAnalyses = db.prepare(`
        SELECT COUNT(*) as count FROM analyses 
        WHERE DATE(created_at) = DATE('now')
    `).get();
    const authenticCount = db.prepare(`
        SELECT COUNT(*) as count FROM analyses WHERE result = 'authentic'
    `).get();
    const syntheticCount = db.prepare(`
        SELECT COUNT(*) as count FROM analyses WHERE result = 'synthetic'
    `).get();
    const uncertainCount = db.prepare(`
        SELECT COUNT(*) as count FROM analyses WHERE result = 'uncertain'
    `).get();
    
    return {
        totalAnalyses: totalAnalyses.count,
        todayAnalyses: todayAnalyses.count,
        authenticCount: authenticCount.count,
        syntheticCount: syntheticCount.count,
        uncertainCount: uncertainCount.count,
        authenticPercentage: totalAnalyses.count > 0 
            ? ((authenticCount.count / totalAnalyses.count) * 100).toFixed(1) 
            : 0,
        syntheticPercentage: totalAnalyses.count > 0 
            ? ((syntheticCount.count / totalAnalyses.count) * 100).toFixed(1) 
            : 0
    };
};

const getUserByEmail = (email) => {
    const stmt = db.prepare('SELECT * FROM users WHERE email = ?');
    return stmt.get(email);
};

// Create demo user if not exists
const demoUser = getUserByEmail('demo@deepfake-detector.com');
if (!demoUser) {
    createUser('demo@deepfake-detector.com', 'demo123', 'Demo User', 'MiniMax Inc.');
    console.log('✅ Demo user created: demo@deepfake-detector.com / demo123');
}

module.exports = {
    db,
    createUser,
    validateUser,
    getUserByApiKey,
    getUserById,
    createAnalysis,
    updateAnalysis,
    getAnalysisById,
    getUserAnalyses,
    getRecentAnalyses,
    logApiUsage,
    getStatistics
};
