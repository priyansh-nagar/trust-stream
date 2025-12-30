"""
Database management for DeepFake Detector
SQLAlchemy-based SQLite database
"""

import os
import sqlite3
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
import bcrypt

# Database configuration
DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'deepfake_detector.db')

# Ensure data directory exists
os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

# Create engine
engine = create_engine(f'sqlite:///{DB_PATH}', echo=False)
SessionLocal = scoped_session(sessionmaker(autocommit=False, autoflush=False, bind=engine))
Base = declarative_base()

# Database models
class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255), nullable=False)
    organization = Column(String(255), nullable=True)
    api_key = Column(String(255), unique=True, nullable=True)
    plan = Column(String(50), default='free')
    credits = Column(Integer, default=100)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def check_password(self, password):
        """Verify password"""
        return bcrypt.checkpw(password.encode('utf-8'), self.password_hash.encode('utf-8'))
    
    def to_dict(self):
        """Convert to dictionary (excluding sensitive data)"""
        return {
            'id': self.id,
            'email': self.email,
            'name': self.name,
            'organization': self.organization,
            'api_key': self.api_key,
            'plan': self.plan,
            'credits': self.credits,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class Analysis(Base):
    __tablename__ = 'analyses'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    session_id = Column(String(100), nullable=True)
    file_name = Column(String(500), nullable=False)
    file_type = Column(String(100), nullable=False)
    file_size = Column(Integer, nullable=True)
    file_path = Column(String(1000), nullable=True)
    analysis_type = Column(String(50), default='image')
    
    # Results
    result = Column(String(50), nullable=True)
    confidence_score = Column(Float, default=0.0)
    authentic_score = Column(Float, default=0.0)
    synthetic_score = Column(Float, default=0.0)
    manipulation_score = Column(Float, default=0.0)
    
    # Details
    artifacts_detected = Column(Text, nullable=True)  # JSON string
    metadata_json = Column(Text, nullable=True)  # JSON string
    detailed_analysis = Column(Text, nullable=True)  # JSON string
    recommendations = Column(Text, nullable=True)  # JSON string
    
    processing_time = Column(Integer, nullable=True)
    status = Column(String(50), default='completed')
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        import json
        return {
            'id': self.id,
            'file_name': self.file_name,
            'file_type': self.file_type,
            'analysis_type': self.analysis_type,
            'result': self.result,
            'confidence_score': self.confidence_score,
            'authentic_score': self.authentic_score,
            'synthetic_score': self.synthetic_score,
            'manipulation_score': self.manipulation_score,
            'artifacts_detected': json.loads(self.artifacts_detected) if self.artifacts_detected else [],
            'metadata': json.loads(self.metadata_json) if self.metadata_json else {},
            'processing_time': self.processing_time,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class APIUsage(Base):
    __tablename__ = 'api_usage'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    api_key = Column(String(255), nullable=True)
    endpoint = Column(String(255), nullable=False)
    request_data = Column(Text, nullable=True)
    response_status = Column(Integer, default=200)
    processing_time = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


# Create tables
def init_db():
    """Initialize database and create tables"""
    Base.metadata.create_all(bind=engine)
    
    # Create demo user if not exists
    session = SessionLocal()
    demo_user = session.query(User).filter(User.email == 'demo@deepfake-detector.com').first()
    
    if not demo_user:
        import uuid
        demo_user = User(
            email='demo@deepfake-detector.com',
            name='Demo User',
            organization='MiniMax Inc.',
            api_key=f'df_{uuid.uuid4().hex}_{datetime.now().strftime("%Y%m")}',
            plan='professional'
        )
        demo_user.set_password('demo123')
        session.add(demo_user)
        session.commit()
        print("✅ Demo user created: demo@deepfake-detector.com / demo123")
    
    session.close()


def get_db():
    """Get database session"""
    return SessionLocal


def generate_api_key():
    """Generate a unique API key"""
    import uuid
    return f'df_{uuid.uuid4().hex}_{datetime.now().strftime("%Y%m%d%H%M%S")}'


# User operations
def create_user(email, password, name, organization=None):
    """Create a new user"""
    session = get_db()
    try:
        # Check if user exists
        existing = session.query(User).filter(User.email == email).first()
        if existing:
            return None, 'User with this email already exists'
        
        user = User(
            email=email,
            name=name,
            organization=organization,
            api_key=generate_api_key()
        )
        user.set_password(password)
        
        session.add(user)
        session.commit()
        
        return user, None
    except Exception as e:
        session.rollback()
        return None, str(e)
    finally:
        session.close()


def authenticate_user(email, password):
    """Authenticate user with email and password"""
    session = get_db()
    try:
        user = session.query(User).filter(User.email == email).first()
        
        if user and user.check_password(password):
            return user, None
        
        return None, 'Invalid email or password'
    finally:
        session.close()


def get_user_by_api_key(api_key):
    """Get user by API key"""
    session = get_db()
    try:
        return session.query(User).filter(User.api_key == api_key).first()
    finally:
        session.close()


def get_user_by_id(user_id):
    """Get user by ID"""
    session = get_db()
    try:
        user = session.query(User).filter(User.id == user_id).first()
        if user:
            return user.to_dict()
        return None
    finally:
        session.close()


# Analysis operations
def create_analysis(data):
    """Create a new analysis record"""
    session = get_db()
    try:
        analysis = Analysis(
            user_id=data.get('user_id'),
            session_id=data.get('session_id'),
            file_name=data.get('file_name'),
            file_type=data.get('file_type'),
            file_size=data.get('file_size'),
            file_path=data.get('file_path'),
            analysis_type=data.get('analysis_type', 'image'),
            status='pending'
        )
        
        session.add(analysis)
        session.commit()
        
        return analysis.id
    except Exception as e:
        session.rollback()
        return None
    finally:
        session.close()


def update_analysis(analysis_id, data):
    """Update analysis with results"""
    session = get_db()
    try:
        analysis = session.query(Analysis).filter(Analysis.id == analysis_id).first()
        
        if not analysis:
            return False
        
        if 'result' in data:
            analysis.result = data['result']
        if 'confidence_score' in data:
            analysis.confidence_score = data['confidence_score']
        if 'authentic_score' in data:
            analysis.authentic_score = data['authentic_score']
        if 'synthetic_score' in data:
            analysis.synthetic_score = data['synthetic_score']
        if 'manipulation_score' in data:
            analysis.manipulation_score = data['manipulation_score']
        if 'artifacts_detected' in data:
            import json
            analysis.artifacts_detected = json.dumps(data['artifacts_detected'])
        if 'metadata' in data:
            import json
            analysis.metadata_json = json.dumps(data['metadata'])
        if 'detailed_analysis' in data:
            import json
            analysis.detailed_analysis = json.dumps(data['detailed_analysis'])
        if 'recommendations' in data:
            import json
            analysis.recommendations = json.dumps(data['recommendations'])
        if 'processing_time' in data:
            analysis.processing_time = data['processing_time']
        if 'status' in data:
            analysis.status = data['status']
        
        session.commit()
        return True
    except Exception as e:
        session.rollback()
        return False
    finally:
        session.close()


def get_analysis_by_id(analysis_id):
    """Get analysis by ID"""
    session = get_db()
    try:
        analysis = session.query(Analysis).filter(Analysis.id == analysis_id).first()
        if analysis:
            return analysis.to_dict()
        return None
    finally:
        session.close()


def get_user_analyses(user_id, limit=50):
    """Get analyses for a user"""
    session = get_db()
    try:
        analyses = session.query(Analysis)\
            .filter(Analysis.user_id == user_id)\
            .order_by(Analysis.created_at.desc())\
            .limit(limit)\
            .all()
        
        return [a.to_dict() for a in analyses]
    finally:
        session.close()


def get_recent_analyses(limit=10):
    """Get recent analyses (for demo stats)"""
    session = get_db()
    try:
        analyses = session.query(Analysis)\
            .order_by(Analysis.created_at.desc())\
            .limit(limit)\
            .all()
        
        return [a.to_dict() for a in analyses]
    finally:
        session.close()


def get_statistics():
    """Get platform statistics"""
    session = get_db()
    try:
        from sqlalchemy import func
        
        total = session.query(func.count(Analysis.id)).scalar() or 0
        
        today = datetime.utcnow().date()
        today_count = session.query(func.count(Analysis.id))\
            .filter(func.date(Analysis.created_at) == today)\
            .scalar() or 0
        
        authentic_count = session.query(func.count(Analysis.id))\
            .filter(Analysis.result == 'authentic')\
            .scalar() or 0
        
        synthetic_count = session.query(func.count(Analysis.id))\
            .filter(Analysis.result == 'synthetic')\
            .scalar() or 0
        
        uncertain_count = session.query(func.count(Analysis.id))\
            .filter(Analysis.result == 'uncertain')\
            .scalar() or 0
        
        return {
            'total_analyses': total,
            'today_analyses': today_count,
            'authentic_count': authentic_count,
            'synthetic_count': synthetic_count,
            'uncertain_count': uncertain_count,
            'authentic_percentage': round((authentic_count / total * 100), 1) if total > 0 else 0,
            'synthetic_percentage': round((synthetic_count / total * 100), 1) if total > 0 else 0
        }
    finally:
        session.close()


def log_api_usage(api_key, endpoint, request_data, response_status, processing_time=None):
    """Log API usage"""
    session = get_db()
    try:
        import json
        usage = APIUsage(
            api_key=api_key,
            endpoint=endpoint,
            request_data=json.dumps(request_data) if request_data else None,
            response_status=response_status,
            processing_time=processing_time
        )
        session.add(usage)
        session.commit()
    except Exception as e:
        session.rollback()
    finally:
        session.close()


# Initialize database on import
init_db()
