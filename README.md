# 🛡️ DeepFake Detector - Streamlit Edition

AI-Powered platform for detecting deepfakes and AI-generated images with high accuracy.

## 🌟 Features

- **Real-time Analysis**: Get instant results for images and videos
- **Multiple Detection Methods**: Noise patterns, compression artifacts, edge consistency, color analysis
- **Detailed Reports**: Confidence scores, artifact detection, and actionable recommendations
- **User Dashboard**: Track your analysis history and statistics
- **API Access**: Integrate deepfake detection into your applications
- **Batch Processing**: Analyze multiple files at once

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip or conda

### Installation

1. **Clone or extract the project**
   ```bash
   cd deepfake-detector
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   streamlit run app.py
   ```

4. **Open your browser**
   Navigate to: `http://localhost:8501`

## 📖 Usage

### Web Interface

1. **Home Page**: Upload images or videos for analysis
2. **Dashboard**: View your analysis history and statistics (login required)
3. **API Docs**: Learn how to integrate the API into your applications

### Demo Credentials

- **Email**: demo@deepfake-detector.com
- **Password**: demo123

## 🔌 API Integration

### Endpoints

#### Analyze Media
```bash
curl -X POST http://localhost:8501/api/v1/analyze \
  -H "X-API-Key: YOUR_API_KEY" \
  -F "file=@image.jpg"
```

#### Batch Analysis
```bash
curl -X POST http://localhost:8501/api/v1/analyze/batch \
  -H "X-API-Key: YOUR_API_KEY" \
  -F "files=@image1.jpg" \
  -F "files=@image2.jpg"
```

#### Get Analysis Result
```bash
curl -X GET http://localhost:8501/api/v1/analysis/{id} \
  -H "X-API-Key: YOUR_API_KEY"
```

#### Health Check
```bash
curl -X GET http://localhost:8501/api/v1/health
```

### Response Format

```json
{
  "success": true,
  "analysisId": "uuid",
  "result": "authentic",
  "confidenceScore": 85.5,
  "authenticScore": 85.5,
  "syntheticScore": 14.5,
  "manipulationScore": 0,
  "artifactsDetected": [
    {
      "type": "noise",
      "severity": "low",
      "description": "Inconsistent noise patterns detected"
    }
  ],
  "metadata": {
    "width": 800,
    "height": 600,
    "format": "jpeg"
  },
  "processingTime": 150
}
```

## 🔍 Detection Methods

The platform uses multiple detection techniques:

1. **Noise Pattern Analysis**: Detects inconsistencies in image noise
2. **Compression Artifact Detection**: Identifies compression artifacts
3. **Edge Consistency Analysis**: Checks for unnatural edge patterns
4. **Color Consistency Analysis**: Analyzes color distribution and banding
5. **EXIF Metadata Analysis**: Checks metadata authenticity
6. **Deep Learning Feature Extraction**: Uses CV-based heuristics

## 📊 Result Interpretation

- **Authentic** (Green): Image appears to be genuine
- **Synthetic** (Red): Strong indicators of AI generation
- **Manipulated** (Yellow): Signs of manual editing detected
- **Uncertain** (Orange): Inconclusive results, manual review recommended

## 🏗️ Project Structure

```
deepfake-detector/
├── app.py                 # Main Streamlit application
├── api.py                 # API routes for integration
├── database.py            # Database models and operations
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── services/
│   └── detection.py      # AI detection algorithms
└── data/                  # SQLite database (auto-created)
```

## 🛠️ Development

### Running Tests
```bash
# Test the detection service
python -c "from services.detection import detector; result = detector.analyze_image('test.jpg', 'test.jpg'); print(result)"
```

### Adding New Detection Methods

1. Add new analysis method in `services/detection.py`
2. Update the `_combine_analysis` method
3. Adjust weights in `_calculate_confidence_scores`

## 📝 License

MIT License - Feel free to use and modify for your projects.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📧 Support

For questions or issues, please open an issue on GitHub.

---

**🛡️ Protect digital trust with AI-powered media verification**
