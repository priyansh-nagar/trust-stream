const express = require('express');
const router = express.Router();
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');
const { createAnalysis, updateAnalysis, getAnalysisById, getUserAnalyses, getUserById } = require('../database');
const detectionService = require('../services/detection');

// Configure multer for file uploads
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        const uploadDir = path.join(__dirname, '../../uploads');
        if (!fs.existsSync(uploadDir)) {
            fs.mkdirSync(uploadDir, { recursive: true });
        }
        cb(null, uploadDir);
    },
    filename: (req, file, cb) => {
        const uniqueName = `${uuidv4()}${path.extname(file.originalname)}`;
        cb(null, uniqueName);
    }
});

const fileFilter = (req, file, cb) => {
    const allowedTypes = ['image/jpeg', 'image/png', 'image/bmp', 'image/webp', 'video/mp4', 'video/quicktime', 'video/x-msvideo'];
    if (allowedTypes.includes(file.mimetype)) {
        cb(null, true);
    } else {
        cb(new Error('Invalid file type. Only images (JPEG, PNG, BMP, WebP) and videos (MP4, AVI, MOV) are allowed.'), false);
    }
};

const upload = multer({
    storage: storage,
    fileFilter: fileFilter,
    limits: { fileSize: 100 * 1024 * 1024 }
});

// Separate multer config for batch uploads
const batchUpload = multer({
    storage: storage,
    fileFilter: fileFilter,
    limits: { fileSize: 100 * 1024 * 1024, files: 10 }
});

// Analyze image endpoint
router.post('/analyze', upload.single('file'), async (req, res) => {
    try {
        if (!req.file) {
            return res.status(400).json({ error: 'No file uploaded' });
        }

        // Get user if authenticated
        let userId = null;
        const authHeader = req.headers.authorization;
        if (authHeader && authHeader.startsWith('Bearer ')) {
            const { getUserById } = require('../database');
            const jwt = require('jsonwebtoken');
            const JWT_SECRET = process.env.JWT_SECRET || 'deepfake-detector-secret-key-2024';
            try {
                const decoded = jwt.verify(authHeader.split(' ')[1], JWT_SECRET);
                userId = decoded.id;
            } catch (e) {
                // Invalid token, continue without user
            }
        }

        // Create analysis record
        const analysisId = createAnalysis({
            userId: userId,
            fileName: req.file.originalname,
            fileType: req.file.mimetype,
            filePath: req.file.path,
            fileSize: req.file.size,
            analysisType: req.file.mimetype.startsWith('video/') ? 'video' : 'image'
        });

        // Perform analysis
        let result;
        if (req.file.mimetype.startsWith('video/')) {
            result = await detectionService.analyzeVideo(req.file.path, req.file.originalname);
        } else {
            result = await detectionService.analyzeImage(req.file.path, req.file.originalname);
        }

        // Update analysis with results
        if (result.success) {
            updateAnalysis(analysisId, {
                result: result.result,
                confidenceScore: result.confidenceScore,
                authenticScore: result.authenticScore,
                syntheticScore: result.syntheticScore,
                manipulationScore: result.manipulationScore,
                artifactsDetected: JSON.stringify(result.artifactsDetected),
                metadata: JSON.stringify(result.metadata),
                processingTime: result.metadata.processingTime,
                status: 'completed'
            });
        } else {
            updateAnalysis(analysisId, {
                status: 'failed',
                result: 'error'
            });
        }

        // Add analysis ID to result
        result.analysisId = analysisId;

        res.json(result);
    } catch (error) {
        console.error('Analysis error:', error);
        res.status(500).json({ error: error.message });
    }
});

// Batch analyze images
router.post('/analyze/batch', batchUpload.array('files', 10), async (req, res) => {
    try {
        if (!req.files || req.files.length === 0) {
            return res.status(400).json({ error: 'No files uploaded' });
        }

        const results = [];
        const analysisIds = [];

        // Analyze all files
        for (const file of req.files) {
            let result;
            if (file.mimetype.startsWith('video/')) {
                result = await detectionService.analyzeVideo(file.path, file.originalname);
            } else {
                result = await detectionService.analyzeImage(file.path, file.originalname);
            }
            results.push(result);
            analysisIds.push(result.analysisId);
        }

        res.json({
            success: true,
            totalFiles: req.files.length,
            results: results,
            analysisIds: analysisIds
        });
    } catch (error) {
        console.error('Batch analysis error:', error);
        res.status(500).json({ error: error.message });
    }
});

// Get analysis result
router.get('/:id', (req, res) => {
    try {
        const analysis = getAnalysisById(req.params.id);
        
        if (!analysis) {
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
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// Get user's analysis history
router.get('/history/me', (req, res) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.status(401).json({ error: 'Unauthorized' });
    }
    
    const jwt = require('jsonwebtoken');
    const JWT_SECRET = process.env.JWT_SECRET || 'deepfake-detector-secret-key-2024';
    
    try {
        const decoded = jwt.verify(authHeader.split(' ')[1], JWT_SECRET);
        const limit = parseInt(req.query.limit) || 50;
        const offset = parseInt(req.query.offset) || 0;
        
        const analyses = getUserAnalyses(decoded.id, limit, offset);
        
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
    } catch (error) {
        res.status(401).json({ error: 'Invalid token' });
    }
});

// Delete analysis
router.delete('/:id', (req, res) => {
    const authHeader = req.headers.authorization;
    
    if (!authHeader || !authHeader.startsWith('Bearer ')) {
        return res.status(401).json({ error: 'Unauthorized' });
    }
    
    const jwt = require('jsonwebtoken');
    const JWT_SECRET = process.env.JWT_SECRET || 'deepfake-detector-secret-key-2024';
    
    try {
        const decoded = jwt.verify(authHeader.split(' ')[1], JWT_SECRET);
        const { db } = require('../database');
        
        const analysis = getAnalysisById(req.params.id);
        if (!analysis) {
            return res.status(404).json({ error: 'Analysis not found' });
        }
        
        if (analysis.user_id !== decoded.id) {
            return res.status(403).json({ error: 'Not authorized to delete this analysis' });
        }
        
        // Delete from database
        const stmt = db.prepare('DELETE FROM analyses WHERE id = ?');
        stmt.run(req.params.id);
        
        // Delete file if exists
        if (analysis.file_path && fs.existsSync(analysis.file_path)) {
            fs.unlinkSync(analysis.file_path);
        }
        
        res.json({ success: true, message: 'Analysis deleted successfully' });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

module.exports = router;
