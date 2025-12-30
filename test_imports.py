"""
Test script to verify imports work correctly
Run this to check if all modules are importable
"""

import sys
import os

# Add current directory to path
APP_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP_DIR)
sys.path.insert(0, os.path.join(APP_DIR, 'services'))

print("=" * 60)
print("🧪 Testing Imports for DeepFake Detector")
print("=" * 60)

# Test 1: Database import
print("\n1. Testing database import...")
try:
    from database import init_db, get_user_analyses, get_statistics, get_recent_analyses
    print("   ✅ Database module imported successfully")
    
    # Initialize database
    init_db()
    print("   ✅ Database initialized successfully")
except Exception as e:
    print(f"   ❌ Database import failed: {e}")
    sys.exit(1)

# Test 2: Services import
print("\n2. Testing services import...")
try:
    from services.detection import detector, DeepfakeDetector
    print("   ✅ Detection service imported successfully")
    
    # Test detector initialization
    if hasattr(detector, 'model_version'):
        print(f"   ✅ Detector ready (version: {detector.model_version})")
except Exception as e:
    print(f"   ❌ Services import failed: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Test image analysis (with a simple test)
print("\n3. Testing image analysis...")
try:
    import numpy as np
    import cv2
    
    # Create a simple test image
    test_image = np.zeros((100, 100, 3), dtype=np.uint8)
    test_image[:, :] = (128, 128, 128)  # Gray image
    
    # Save temporarily
    import tempfile
    temp_dir = tempfile.mkdtemp()
    test_path = os.path.join(temp_dir, 'test.jpg')
    cv2.imwrite(test_path, test_image)
    
    # Analyze
    result = detector.analyze_image(test_path, 'test.jpg')
    
    print(f"   ✅ Analysis completed successfully")
    print(f"   📊 Result: {result.result}")
    print(f"   🎯 Confidence: {result.confidence_score}%")
    
    # Cleanup
    os.remove(test_path)
    os.rmdir(temp_dir)
    
except Exception as e:
    print(f"   ⚠️  Image analysis test failed (non-critical): {e}")
    import traceback
    traceback.print_exc()

# Test 4: Check Streamlit availability
print("\n4. Testing Streamlit...")
try:
    import streamlit as st
    print(f"   ✅ Streamlit version: {st.__version__}")
except ImportError:
    print("   ⚠️  Streamlit not installed (run: pip install streamlit)")

print("\n" + "=" * 60)
print("🎉 All critical imports working correctly!")
print("=" * 60)
print("\n📝 Next steps:")
print("   1. Run: streamlit run app.py")
print("   2. Open: http://localhost:8501")
print("   3. Upload an image or video for analysis")
print("\n🔑 Demo credentials:")
print("   Email: demo@deepfake-detector.com")
print("   Password: demo123")
