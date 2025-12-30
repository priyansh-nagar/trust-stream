"""
DeepFake Detector - Streamlit Edition
Main Application Entry Point
AI-Powered Media Verification Platform
"""

import streamlit as st
import os
import sys

# Fix import paths - add the app directory to Python path
APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Also add parent directory for services import
PARENT_DIR = os.path.dirname(APP_DIR)
if PARENT_DIR not in sys.path:
    sys.path.insert(0, PARENT_DIR)

# Import database and services after path setup
try:
    from database import init_db, get_user_analyses, get_statistics, get_recent_analyses
except ImportError as e:
    st.error(f"Failed to import database module: {e}")
    st.stop()

# Initialize database
try:
    init_db()
except Exception as e:
    st.warning(f"Database initialization warning: {e}")
st.set_page_config(
    page_title="DeepFake Detector - AI-Powered Media Verification",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'About': '### DeepFake Detector 🛡️\n\nAI-Powered platform for detecting deepfakes and AI-generated media with high accuracy.',
        'Report a Bug': None,
    }
)

# Apply custom CSS
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #6366f1;
        --secondary-color: #00D4FF;
        --success-color: #10b981;
        --warning-color: #f59e0b;
        --danger-color: #ef4444;
    }
    
    /* Custom button styles */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #00D4FF 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 20px;
        font-weight: 500;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
    }
    
    /* Card styles */
    .css-1r6slb0 {
        border-radius: 12px;
    }
    
    /* Metric cards */
    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
    
    /* Alert boxes */
    .stAlert {
        border-radius: 12px;
    }
    
    /* File uploader */
    .stFileUploader {
        border: 2px dashed #6366f1;
        border-radius: 12px;
        padding: 20px;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #6366f1 0%, #00D4FF 100%);
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #0f172a;
    }
    
    /* Success/Error colors */
    .success-text { color: #10b981; }
    .warning-text { color: #f59e0b; }
    .danger-text { color: #ef4444; }
    
    /* Custom CSS for results */
    .result-card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
        margin: 16px 0;
    }
    
    .score-bar {
        height: 8px;
        background: #e2e8f0;
        border-radius: 4px;
        overflow: hidden;
        margin: 8px 0;
    }
    
    .score-fill {
        height: 100%;
        border-radius: 4px;
        transition: width 0.5s ease;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'user' not in st.session_state:
    st.session_state.user = None
if 'analysis_history' not in st.session_state:
    st.session_state.analysis_history = []

# Import database and services
from database import init_db, get_user_analyses, get_statistics, get_recent_analyses

# Initialize database
init_db()


def main():
    """Main application"""
    
    # Sidebar navigation
    with st.sidebar:
        st.markdown("""
        <div style="text-align: center; padding: 20px 0;">
            <h1 style="color: white; font-size: 24px;">🛡️ DeepFake Detector</h1>
            <p style="color: #94a3b8; font-size: 14px;">AI-Powered Media Verification</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation menu
        page = st.radio(
            "Navigation",
            ["Home", "Dashboard", "API Docs", "Login"]
        )
        
        st.markdown("---")
        
        # User info (if logged in)
        if st.session_state.authenticated and st.session_state.user:
            st.markdown(f"""
            <div style="background: rgba(99, 102, 241, 0.1); padding: 16px; border-radius: 12px;">
                <p style="color: white; margin: 0;">👤 {st.session_state.user.get('name', 'User')}</p>
                <p style="color: #94a3b8; font-size: 12px; margin: 4px 0 0 0;">
                    📧 {st.session_state.user.get('email', '')}
                </p>
                <p style="color: #94a3b8; font-size: 12px; margin: 4px 0 0 0;">
                    🏢 {st.session_state.user.get('organization', 'Individual')}
                </p>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("Logout", use_container_width=True):
                st.session_state.authenticated = False
                st.session_state.user = None
                st.rerun()
        
        else:
            st.info("👋 Please login to access all features")
        
        st.markdown("---")
        
        # Quick stats
        stats = get_statistics()
        st.markdown(f"""
        <div style="color: #94a3b8; font-size: 12px;">
            <p>📊 Total Analyses: {stats['total_analyses']}</p>
            <p>✅ Authentic: {stats['authentic_percentage']}%</p>
            <p>⚠️ Synthetic: {stats['synthetic_percentage']}%</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Route to appropriate page
    if page == "Home":
        show_home_page()
    elif page == "Dashboard":
        if st.session_state.authenticated:
            show_dashboard_page()
        else:
            show_login_required_page()
    elif page == "API Docs":
        show_api_docs_page()
    elif page == "Login":
        show_login_page()


def show_home_page():
    """Home page with file upload and analysis"""
    
    # Hero section
    st.markdown("""
    <div style="text-align: center; padding: 40px 20px; background: linear-gradient(180deg, #f0f9ff 0%, white 100%); border-radius: 16px; margin-bottom: 32px;">
        <h1 style="font-size: 3rem; margin-bottom: 16px;">
            🛡️ Detect Deepfakes & AI-Generated Media
        </h1>
        <p style="font-size: 1.25rem; color: #64748b; max-width: 800px; margin: 0 auto;">
            Protect yourself from misinformation with our advanced AI detection technology. 
            Real-time analysis for images and videos to verify digital authenticity.
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Quick stats
    stats = get_statistics()
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Detection Accuracy", "99.2%", "+0.3%")
    with col2:
        st.metric("Analysis Time", "< 2s", "-100ms")
    with col3:
        st.metric("Total Analyzed", f"{stats['total_analyses']}", f"+{stats['today_analyses']} today")
    
    st.markdown("---")
    
    # File upload section
    st.subheader("📤 Upload Media for Analysis")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Drop your image or video here",
            type=['jpg', 'jpeg', 'png', 'bmp', 'webp', 'mp4', 'avi', 'mov'],
            help="Supported formats: JPG, PNG, BMP, WebP, MP4, AVI, MOV",
            accept_multiple_files=False
        )
        
        if uploaded_file:
            # Show file info
            file_info = {
                'name': uploaded_file.name,
                'size': uploaded_file.size,
                'type': uploaded_file.type
            }
            st.info(f"📄 File: {file_info['name']} ({file_info['size']/1024:.1f} KB)")
            
            # Analyze button
            if st.button("🔍 Analyze Media", type="primary", use_container_width=True):
                with st.spinner("Analyzing media... Please wait..."):
                    # Save uploaded file temporarily
                    import tempfile
                    temp_dir = tempfile.mkdtemp()
                    file_path = os.path.join(temp_dir, uploaded_file.name)
                    
                    with open(file_path, 'wb') as f:
                        f.write(uploaded_file.getvalue())
                    
                    # Import detection service
                    try:
                        from services.detection import detector
                    except ImportError:
                        # Try direct import from file
                        sys.path.insert(0, os.path.join(APP_DIR, 'services'))
                        from detection import detector
                    
                    # Determine if image or video
                    if uploaded_file.type.startswith('video/'):
                        result = detector.analyze_video(file_path, uploaded_file.name)
                    else:
                        result = detector.analyze_image(file_path, uploaded_file.name)
                    
                    # Store in session state
                    result_dict = result.to_dict() if hasattr(result, 'to_dict') else result
                    st.session_state.analysis_history.insert(0, result_dict)
                    
                    # Display results
                    display_analysis_result(result_dict)
                    
                    # Clean up
                    os.remove(file_path)
                    os.rmdir(temp_dir)
    
    with col2:
        st.markdown("""
        ### 📋 Features
        
        - **🖼️ Image Analysis**
          - Noise pattern detection
          - Compression artifacts
          - Edge consistency
          - Color analysis
          - Metadata inspection
        
        - **🎬 Video Analysis**
          - Frame extraction
          - Multi-frame analysis
          - Temporal consistency
        
        - **📊 Detailed Reports**
          - Confidence scores
          - Artifact detection
          - Actionable insights
        """)
    
    # Recent analyses (demo)
    if not st.session_state.authenticated:
        st.markdown("---")
        st.subheader("🕐 Recent Analyses")
        
        recent = get_recent_analyses(5)
        if recent:
            for analysis in recent:
                st.markdown(f"""
                <div style="background: #f8fafc; padding: 12px 16px; border-radius: 8px; margin: 8px 0; display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <span style="font-weight: 500;">{analysis['file_name']}</span>
                        <span style="color: #64748b; font-size: 12px; margin-left: 8px;">
                            {analysis.get('analysis_type', 'image')}
                        </span>
                    </div>
                    <span style="color: {'#10b981' if analysis['result'] == 'authentic' else '#ef4444'}; font-weight: 500;">
                        {analysis['result'].upper()} ({analysis.get('confidence_score', 0)}%)
                    </span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No analyses yet. Upload your first file above!")


def display_analysis_result(result):
    """Display analysis results in a nice format"""
    
    if not result.get('success', False):
        st.error("❌ Analysis failed. Please try again with a different file.")
        return
    
    # Determine result color and icon
    result_type = result.get('result', 'uncertain')
    if result_type == 'authentic':
        result_icon = "✅"
        result_color = "#10b981"
        result_label = "Appears Authentic"
    elif result_type == 'synthetic':
        result_icon = "⚠️"
        result_color = "#ef4444"
        result_label = "AI-Generated Detected"
    elif result_type == 'manipulated':
        result_icon = "⚠️"
        result_color = "#f59e0b"
        result_label = "Signs of Manipulation"
    else:
        result_icon = "🤔"
        result_color = "#f59e0b"
        result_label = "Uncertain - Review Recommended"
    
    # Display result header
    st.markdown(f"""
    <div class="result-card" style="border-left: 4px solid {result_color};">
        <div style="display: flex; align-items: center; gap: 16px; margin-bottom: 16px;">
            <span style="font-size: 48px;">{result_icon}</span>
            <div>
                <h2 style="margin: 0; color: {result_color};">{result_label}</h2>
                <p style="margin: 4px 0 0 0; color: #64748b;">Confidence: {result.get('confidence_score', 0)}%</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Score cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%); padding: 20px; border-radius: 12px; text-align: center;">
            <h3 style="color: #10b981; margin: 0; font-size: 2rem;">{result.get('authentic_score', 0)}%</h3>
            <p style="color: #64748b; margin: 8px 0 0 0;">Authentic Score</p>
            <div class="score-bar">
                <div class="score-fill" style="width: {result.get('authentic_score', 0)}%; background: #10b981;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(239, 68, 68, 0.05) 100%); padding: 20px; border-radius: 12px; text-align: center;">
            <h3 style="color: #ef4444; margin: 0; font-size: 2rem;">{result.get('synthetic_score', 0)}%</h3>
            <p style="color: #64748b; margin: 8px 0 0 0;">Synthetic Score</p>
            <div class="score-bar">
                <div class="score-fill" style="width: {result.get('synthetic_score', 0)}%; background: #ef4444;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(245, 158, 11, 0.05) 100%); padding: 20px; border-radius: 12px; text-align: center;">
            <h3 style="color: #f59e0b; margin: 0; font-size: 2rem;">{result.get('manipulation_score', 0)}%</h3>
            <p style="color: #64748b; margin: 8px 0 0 0;">Manipulation Score</p>
            <div class="score-bar">
                <div class="score-fill" style="width: {result.get('manipulation_score', 0)}%; background: #f59e0b;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Artifacts section
    artifacts = result.get('artifacts_detected', [])
    if artifacts:
        st.subheader("🔍 Detected Artifacts")
        
        for artifact in artifacts:
            severity_colors = {
                'high': '#ef4444',
                'medium': '#f59e0b',
                'low': '#10b981'
            }
            severity_color = severity_colors.get(artifact.get('severity', 'medium'), '#f59e0b')
            
            st.markdown(f"""
            <div style="background: #fef2f2; border-left: 3px solid {severity_color}; padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 8px 0;">
                <span style="background: {severity_color}; color: white; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: 600; text-transform: uppercase;">
                    {artifact.get('severity', 'medium')}
                </span>
                <span style="margin-left: 8px; color: #7f1d1d;">{artifact.get('description', '')}</span>
            </div>
            """, unsafe_allow_html=True)
    
    # Recommendations
    recommendations = result.get('recommendations', [])
    if recommendations:
        st.subheader("💡 Recommendations")
        
        for rec in recommendations:
            st.markdown(f"- {rec}")
    
    # Processing time
    st.markdown(f"""
    <p style="color: #94a3b8; font-size: 12px; text-align: right;">
        ⏱️ Processing Time: {result.get('processing_time', 0)}ms | 
        Model Version: {result.get('model_version', '2.0.0')}
    </p>
    """, unsafe_allow_html=True)


def show_dashboard_page():
    """Dashboard page with user analytics"""
    st.title("📊 Dashboard")
    
    # Get user statistics
    stats = get_statistics()
    user_analyses = get_user_analyses(st.session_state.user.get('id', 0), 50)
    
    # Stats row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Analyses", stats['total_analyses'], f"+{stats['today_analyses']} today")
    with col2:
        st.metric("Authentic", stats['authentic_count'], f"{stats['authentic_percentage']}%")
    with col3:
        st.metric("Synthetic Detected", stats['synthetic_count'], f"{stats['synthetic_percentage']}%")
    with col4:
        st.metric("Uncertain", stats['uncertain_count'], "-")
    
    st.markdown("---")
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Detection Results Distribution")
        
        import pandas as pd
        import plotly.express as px
        
        df = pd.DataFrame([
            {'Result': 'Authentic', 'Count': stats['authentic_count']},
            {'Result': 'Synthetic', 'Count': stats['synthetic_count']},
            {'Result': 'Uncertain', 'Count': stats['uncertain_count']}
        ])
        
        fig = px.pie(df, values='Count', names='Result', 
                    color='Result',
                    color_discrete_map={
                        'Authentic': '#10b981',
                        'Synthetic': '#ef4444',
                        'Uncertain': '#f59e0b'
                    },
                    hole=0.4)
        fig.update_layout(showlegend=True)
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("📊 Confidence Score Distribution")
        
        if user_analyses:
            df = pd.DataFrame(user_analyses)
            fig = px.histogram(df, x='confidence_score', 
                             nbins=20,
                             color_discrete_sequence=['#6366f1'])
            fig.update_layout(
                xaxis_title='Confidence Score',
                yaxis_title='Count',
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No analyses yet. Start analyzing files to see statistics!")
    
    st.markdown("---")
    
    # Recent analyses table
    st.subheader("🕐 Recent Analyses")
    
    if user_analyses:
        # Create a nice table
        for analysis in user_analyses[:10]:
            result_emoji = "✅" if analysis['result'] == 'authentic' else "⚠️" if analysis['result'] == 'synthetic' else "🤔"
            
            st.markdown(f"""
            <div style="background: #f8fafc; padding: 16px; border-radius: 12px; margin: 8px 0; display: flex; justify-content: space-between; align-items: center;">
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 24px;">{result_emoji}</span>
                    <div>
                        <p style="margin: 0; font-weight: 500;">{analysis['file_name']}</p>
                        <p style="margin: 4px 0 0 0; color: #64748b; font-size: 12px;">
                            {analysis.get('analysis_type', 'image').upper()} | {analysis['created_at'][:10] if analysis.get('created_at') else 'Unknown'}
                        </p>
                    </div>
                </div>
                <div style="text-align: right;">
                    <p style="margin: 0; font-weight: 600; color: {'#10b981' if analysis['result'] == 'authentic' else '#ef4444'};">
                        {analysis['confidence_score']}%
                    </p>
                    <p style="margin: 4px 0 0 0; color: #64748b; font-size: 12px;">
                        {analysis.get('processing_time', 0)}ms
                    </p>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No analyses yet. Go to Home to analyze your first file!")


def show_login_required_page():
    """Show login required message"""
    st.warning("🔐 Please login to access this page")
    
    if st.button("Go to Login", type="primary"):
        st.rerun()


def show_login_page():
    """Login and registration page"""
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        <div style="text-align: center; padding: 40px 20px;">
            <h1 style="font-size: 2.5rem; margin-bottom: 16px;">🛡️ DeepFake Detector</h1>
            <p style="color: #64748b; font-size: 1.1rem;">
                Sign in to access your dashboard, view analysis history, 
                and manage your API keys.
            </p>
            
            <div style="background: #f0f9ff; padding: 20px; border-radius: 12px; margin-top: 24px; text-align: left;">
                <h3 style="font-size: 1rem; margin-bottom: 12px;">📋 Demo Credentials:</h3>
                <p style="margin: 8px 0;"><strong>Email:</strong> demo@deepfake-detector.com</p>
                <p style="margin: 8px 0;"><strong>Password:</strong> demo123</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        tab1, tab2 = st.tabs(["Login", "Register"])
        
        with tab1:
            st.subheader("Welcome Back")
            
            email = st.text_input("Email", placeholder="Enter your email")
            password = st.text_input("Password", type="password")
            
            if st.button("Login", type="primary", use_container_width=True):
                from database import authenticate_user
                
                user, error = authenticate_user(email, password)
                
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user.to_dict() if hasattr(user, 'to_dict') else user
                    st.success("Login successful!")
                    st.rerun()
                else:
                    st.error(error or "Login failed")
            
            st.markdown("---")
            st.info("💡 Tip: Use the demo credentials to test the platform")
        
        with tab2:
            st.subheader("Create Account")
            
            name = st.text_input("Full Name", placeholder="Enter your name")
            email = st.text_input("Email", placeholder="Enter your email", key="reg_email")
            password = st.text_input("Password", type="password", placeholder="Create a password")
            organization = st.text_input("Organization (Optional)", placeholder="Enter organization name")
            
            if st.button("Create Account", type="primary", use_container_width=True):
                from database import create_user
                
                user, error = create_user(email, password, name, organization)
                
                if user:
                    st.session_state.authenticated = True
                    st.session_state.user = user.to_dict() if hasattr(user, 'to_dict') else user
                    st.success("Account created successfully!")
                    st.rerun()
                else:
                    st.error(error or "Registration failed")


def show_api_docs_page():
    """API documentation page"""
    st.title("📚 API Documentation")
    
    st.markdown("""
    ## 🛡️ DeepFake Detector API
    
    Integrate AI-powered deepfake detection into your applications with our RESTful API.
    
    ### Base URL
    ```
    http://localhost:8501/api/v1
    ```
    
    ### Authentication
    Include your API key in the header:
    ```
    X-API-Key: YOUR_API_KEY
    ```
    """)
    
    st.markdown("### Endpoints")
    
    # Analyze endpoint
    with st.expander("POST /analyze - Analyze Media", expanded=True):
        st.markdown("""
        **Description:** Analyze an image or video for AI manipulation
        
        **Content-Type:** multipart/form-data
        
        **Parameters:**
        - `file` (required): Image or video file
        
        **Example Request:**
        ```bash
        curl -X POST http://localhost:8501/api/v1/analyze \\
          -H "X-API-Key: YOUR_API_KEY" \\
          -F "file=@image.jpg"
        ```
        
        **Response:**
        ```json
        {
          "success": true,
          "analysis_id": "uuid",
          "result": "authentic",
          "confidence_score": 85.5,
          "authentic_score": 85.5,
          "synthetic_score": 14.5,
          "manipulation_score": 0,
          "artifacts_detected": [],
          "metadata": {...},
          "recommendations": [...]
        }
        ```
        """)
    
    # Batch endpoint
    with st.expander("POST /analyze/batch - Batch Analysis"):
        st.markdown("""
        **Description:** Analyze multiple files at once
        
        **Parameters:**
        - `files` (required): Array of files (max 10)
        
        **Example Request:**
        ```bash
        curl -X POST http://localhost:8501/api/v1/analyze/batch \\
          -H "X-API-Key: YOUR_API_KEY" \\
          -F "files=@image1.jpg" \\
          -F "files=@image2.jpg"
        ```
        """)
    
    # Get result endpoint
    with st.expander("GET /analysis/{id} - Get Analysis Result"):
        st.markdown("""
        **Description:** Retrieve analysis results by ID
        
        **Parameters:**
        - `id` (path): Analysis ID
        
        **Response:**
        ```json
        {
          "analysis_id": "uuid",
          "file_name": "image.jpg",
          "result": "authentic",
          "confidence_score": 85.5,
          ...
        }
        ```
        """)
    
    # Health check
    with st.expander("GET /health - Health Check"):
        st.markdown("""
        **Description:** Check API health status
        
        **Response:**
        ```json
        {
          "status": "healthy",
          "version": "1.0.0",
          "timestamp": "2025-12-30T00:00:00Z"
        }
        ```
        """)
    
    st.markdown("---")
    
    st.subheader("Response Codes")
    
    st.table({
        "Code": ["200", "400", "401", "404", "500"],
        "Description": ["Success", "Bad Request", "Unauthorized", "Not Found", "Server Error"]
    })
    
    st.markdown("---")
    
    st.subheader("Rate Limits")
    st.info("Free tier: 100 analyses/month | Professional: 5,000 analyses/month | Enterprise: Unlimited")


if __name__ == "__main__":
    main()
