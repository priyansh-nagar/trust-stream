const express = require('express');
const router = express.Router();
const jwt = require('jsonwebtoken');
const path = require('path');
const { getUserById, getUserAnalyses, getStatistics } = require('../database');

const JWT_SECRET = process.env.JWT_SECRET || 'deepfake-detector-secret-key-2024';

// Authenticate JWT token
const authenticateToken = (req, res, next) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.redirect('/dashboard/login');
    }
    
    const token = authHeader.split(' ')[1];
    
    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        const user = getUserById(decoded.id);
        
        if (!user) {
            return res.redirect('/dashboard/login');
        }
        
        req.user = user;
        next();
    } catch (error) {
        return res.redirect('/dashboard/login');
    }
};

// Dashboard login page
router.get('/login', (req, res) => {
    res.sendFile(path.join(__dirname, '../../public/dashboard-login.html'));
});

// Dashboard main page
router.get('/', authenticateToken, (req, res) => {
    res.sendFile(__dirname + '/../../public/dashboard.html');
});

// Dashboard API - Get user info
router.get('/api/user', authenticateToken, (req, res) => {
    res.json({
        id: req.user.id,
        email: req.user.email,
        name: req.user.name,
        organization: req.user.organization,
        role: req.user.role,
        plan: req.user.plan,
        credits: req.user.credits
    });
});

// Dashboard API - Get dashboard statistics
router.get('/api/stats', authenticateToken, (req, res) => {
    const stats = getStatistics();
    res.json(stats);
});

// Dashboard API - Get user analyses
router.get('/api/analyses', authenticateToken, (req, res) => {
    const limit = parseInt(req.query.limit) || 20;
    const offset = parseInt(req.query.offset) || 0;
    
    const analyses = getUserAnalyses(req.user.id, limit, offset);
    
    res.json({
        analyses: analyses.map(a => ({
            id: a.id,
            fileName: a.file_name,
            fileType: a.file_type,
            analysisType: a.analysis_type,
            result: a.result,
            confidenceScore: a.confidence_score,
            status: a.status,
            createdAt: a.created_at
        })),
        total: analyses.length
    });
});

// Dashboard API - Get analysis details
router.get('/api/analyses/:id', authenticateToken, (req, res) => {
    const { getAnalysisById } = require('../database');
    const analysis = getAnalysisById(req.params.id);
    
    if (!analysis || analysis.user_id !== req.user.id) {
        return res.status(404).json({ error: 'Analysis not found' });
    }
    
    res.json({
        id: analysis.id,
        fileName: analysis.file_name,
        fileType: analysis.file_type,
        analysisType: analysis.analysis_type,
        result: analysis.result,
        confidenceScore: analysis.confidence_score,
        authenticScore: analysis.authentic_score,
        syntheticScore: analysis.synthetic_score,
        manipulationScore: analysis.manipulation_score,
        artifactsDetected: JSON.parse(analysis.artifacts_detected || '[]'),
        metadata: JSON.parse(analysis.metadata || '{}'),
        processingTime: analysis.processing_time,
        status: analysis.status,
        createdAt: analysis.created_at
    });
});

// Dashboard API - Export data
router.get('/api/export', authenticateToken, (req, res) => {
    const { db } = require('../database');
    const analyses = getUserAnalyses(req.user.id, 1000, 0);
    
    // Create CSV
    const headers = ['ID', 'File Name', 'File Type', 'Result', 'Confidence Score', 'Status', 'Created At'];
    const rows = analyses.map(a => [
        a.id,
        a.file_name,
        a.file_type,
        a.result,
        a.confidence_score || 0,
        a.status,
        a.created_at
    ]);
    
    const csv = [headers.join(','), ...rows.map(r => r.join(','))].join('\n');
    
    res.setHeader('Content-Type', 'text/csv');
    res.setHeader('Content-Disposition', `attachment; filename=export-${Date.now()}.csv`);
    res.send(csv);
});

module.exports = router;
