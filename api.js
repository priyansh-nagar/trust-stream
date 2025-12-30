const express = require('express');
const router = express.Router();
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const { v4: uuidv4 } = require('uuid');
const { getUserByApiKey, createAnalysis, updateAnalysis, getAnalysisById, logApiUsage } = require('../database');
const detectionService = require('../services/detection');

// API Key authentication middleware
const authenticateApiKey = (req, res, next) => {
    const apiKey = req.headers['x-api-key'] || req.query.api_key;
    
    if (!apiKey) {
        return res.status(401).json({
            error: 'API key required',
            message: 'Please provide your API key in the X-API-Key header or api_key query parameter'
        });
    }
    
    const user = getUserByApiKey(apiKey);
    
    if (!user) {
        return res.status(401).json({
            error: 'Invalid API key',
            message: 'The provided API key is not valid'
        });
    }
    
    req.user = user;
    next();
};

// Configure multer for API uploads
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

const upload = multer({
    storage: storage,
    limits: { fileSize: 50 * 1024 * 1024 }
});

// API Documentation endpoint
router.get('/docs', (req, res) => {
    res.json({
        name: 'DeepFake Detector API',
        version: '1.0.0',
        description: 'AI-powered API for detecting deepfakes and AI-generated images',
        endpoints: {
            'POST /api/v1/analyze': {
                description: 'Analyze an image or video for AI manipulation',
                authentication: 'API Key (X-API-Key header)',
                input: 'Multipart form data with file field',
                output: {
                    result: 'String: authentic, synthetic, manipulated, or uncertain',
                    confidenceScore: 'Number: 0-100',
                    authenticScore: 'Number: 0-100',
                    syntheticScore: 'Number: 0-100',
                    manipulationScore: 'Number: 0-100',
                    artifactsDetected: 'Array of detected artifacts',
                    metadata: 'Object with analysis metadata'
                }
            },
            'GET /api/v1/analysis/:id': {
                description: 'Get analysis result by ID',
                authentication: 'API Key (X-API-Key header)',
                output: 'Full analysis result object'
            },
            'GET /api/v1/health': {
                description: 'Check API health status',
                authentication: 'None',
                output: 'Health status object'
            }
        },
        examples: {
            curl: `curl -X POST -H "X-API-Key: YOUR_API_KEY" -F "file=@image.jpg" http://localhost:3000/api/v1/analyze`
        }
    });
});

// Health check endpoint (no auth required)
router.get('/health', (req, res) => {
    res.json({
        status: 'healthy',
        timestamp: new Date().toISOString(),
        version: '1.0.0',
        services: {
            api: 'operational',
            detection: 'operational',
            database: 'operational'
        }
    });
});

// Analyze endpoint with API key authentication
router.post('/analyze', authenticateApiKey, upload.single('file'), async (req, res) => {
    const startTime = Date.now();
    
    try {
        if (!req.file) {
            logApiUsage(req.user.api_key, '/analyze', { error: 'No file' }, 400);
            return res.status(400).json({
                error: 'No file uploaded',
                message: 'Please provide a file in the request'
            });
        }

        const isVideo = req.file.mimetype.startsWith('video/');
        
        // Create analysis record
        const analysisId = createAnalysis({
            userId: req.user.id,
            fileName: req.file.originalname,
            fileType: req.file.mimetype,
            filePath: req.file.path,
            fileSize: req.file.size,
            analysisType: isVideo ? 'video' : 'image'
        });

        // Perform analysis
        let result;
        if (isVideo) {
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

        // Log API usage
        logApiUsage(req.user.api_key, '/analyze', {
            fileName: req.file.originalname,
            fileType: req.file.mimetype,
            fileSize: req.file.size
        }, 200);

        // Return response
        res.json({
            success: true,
            analysisId: analysisId,
            result: result.result,
            confidenceScore: result.confidenceScore,
            authenticScore: result.authenticScore,
            syntheticScore: result.syntheticScore,
            manipulationScore: result.manipulationScore,
            artifactsDetected: result.artifactsDetected,
            metadata: result.metadata,
            processingTime: Date.now() - startTime
        });
    } catch (error) {
        console.error('API analysis error:', error);
        logApiUsage(req.user.api_key, '/analyze', { error: error.message }, 500);
        res.status(500).json({
            error: 'Analysis failed',
            message: error.message
        });
    }
});

// Get analysis result by ID
router.get('/analysis/:id', authenticateApiKey, (req, res) => {
    try {
        const analysis = getAnalysisById(req.params.id);
        
        if (!analysis) {
            return res.status(404).json({
                error: 'Analysis not found',
                message: 'No analysis found with the provided ID'
            });
        }

        // Check if user has access to this analysis
        if (analysis.user_id !== req.user.id) {
            return res.status(403).json({
                error: 'Access denied',
                message: 'You do not have access to this analysis'
            });
        }

        res.json({
            analysisId: analysis.id,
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
        res.status(500).json({
            error: 'Retrieval failed',
            message: error.message
        });
    }
});

// Batch analysis endpoint
router.post('/analyze/batch', authenticateApiKey, upload.array('files', 10), async (req, res) => {
    const startTime = Date.now();
    
    try {
        if (!req.files || req.files.length === 0) {
            return res.status(400).json({
                error: 'No files uploaded',
                message: 'Please provide files in the request'
            });
        }

        if (req.files.length > 10) {
            return res.status(400).json({
                error: 'Too many files',
                message: 'Maximum 10 files per batch request'
            });
        }

        const results = [];
        const analysisIds = [];

        for (const file of req.files) {
            let result;
            const isVideo = file.mimetype.startsWith('video/');
            
            // Create analysis record
            const analysisId = createAnalysis({
                userId: req.user.id,
                fileName: file.originalname,
                fileType: file.mimetype,
                filePath: file.path,
                fileSize: file.size,
                analysisType: isVideo ? 'video' : 'image'
            });

            if (isVideo) {
                result = await detectionService.analyzeVideo(file.path, file.originalname);
            } else {
                result = await detectionService.analyzeImage(file.path, file.originalname);
            }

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

            results.push({
                fileName: file.originalname,
                analysisId: analysisId,
                result: result.result,
                confidenceScore: result.confidenceScore,
                success: result.success
            });
            analysisIds.push(analysisId);
        }

        logApiUsage(req.user.api_key, '/analyze/batch', {
            fileCount: req.files.length
        }, 200);

        res.json({
            success: true,
            totalFiles: req.files.length,
            totalTime: Date.now() - startTime,
            results: results,
            analysisIds: analysisIds
        });
    } catch (error) {
        console.error('Batch analysis error:', error);
        logApiUsage(req.user.api_key, '/analyze/batch', { error: error.message }, 500);
        res.status(500).json({
            error: 'Batch analysis failed',
            message: error.message
        });
    }
});

module.exports = router;
