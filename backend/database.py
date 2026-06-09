"""
Database configuration and ORM models.
Supports SQLite for development and PostgreSQL for production.
"""

import os
from typing import Optional
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, JSON, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

load_dotenv()

# Database URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "sqlite:///./developer_predictor.db"
)

# SQLAlchemy setup
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# ========== ORM Models ==========

class AnalysisRecordDB(Base):
    """Database model for analysis records"""
    __tablename__ = "analysis_records"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    score = Column(Integer, nullable=False)
    prediction = Column(String, nullable=False)
    confidence = Column(Float, nullable=False)
    
    # JSON columns for complex data
    raw_metrics = Column(JSON, nullable=True)
    features = Column(JSON, nullable=True)
    shap_values = Column(JSON, nullable=True)
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'score': self.score,
            'prediction': self.prediction,
            'confidence': self.confidence,
            'raw_metrics': self.raw_metrics,
            'features': self.features,
            'shap_values': self.shap_values,
            'strengths': self.strengths,
            'weaknesses': self.weaknesses,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


class TrainingDatasetDB(Base):
    """Database model for training datasets"""
    __tablename__ = "training_datasets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    
    # Dataset metadata
    sample_count = Column(Integer, nullable=False)
    feature_count = Column(Integer, nullable=False)
    positive_samples = Column(Integer, nullable=False)
    negative_samples = Column(Integer, nullable=False)
    
    # Training results
    train_accuracy = Column(Float, nullable=True)
    test_accuracy = Column(Float, nullable=True)
    roc_auc = Column(Float, nullable=True)
    
    # Dataset storage
    data = Column(JSON, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'sample_count': self.sample_count,
            'feature_count': self.feature_count,
            'positive_samples': self.positive_samples,
            'negative_samples': self.negative_samples,
            'train_accuracy': self.train_accuracy,
            'test_accuracy': self.test_accuracy,
            'roc_auc': self.roc_auc,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


class ModelVersionDB(Base):
    """Database model for model versions"""
    __tablename__ = "model_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    version = Column(String, unique=True, index=True, nullable=False)
    model_type = Column(String, nullable=False)  # e.g., "xgboost"
    
    # Model metrics
    train_accuracy = Column(Float, nullable=False)
    test_accuracy = Column(Float, nullable=False)
    roc_auc = Column(Float, nullable=False)
    f1_score = Column(Float, nullable=False)
    
    # Feature information
    feature_count = Column(Integer, nullable=False)
    feature_names = Column(JSON, nullable=False)
    feature_importance = Column(JSON, nullable=True)
    
    # Training information
    training_samples = Column(Integer, nullable=False)
    hyperparameters = Column(JSON, nullable=False)
    
    # Status
    is_active = Column(Integer, default=0)  # Boolean as integer
    is_production = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'version': self.version,
            'model_type': self.model_type,
            'train_accuracy': self.train_accuracy,
            'test_accuracy': self.test_accuracy,
            'roc_auc': self.roc_auc,
            'f1_score': self.f1_score,
            'feature_count': self.feature_count,
            'feature_names': self.feature_names,
            'feature_importance': self.feature_importance,
            'training_samples': self.training_samples,
            'hyperparameters': self.hyperparameters,
            'is_active': bool(self.is_active),
            'is_production': bool(self.is_production),
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }


class UserFeedbackDB(Base):
    """Database model for user feedback"""
    __tablename__ = "user_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, nullable=False, index=True)
    predicted_score = Column(Integer, nullable=False)
    actual_outcome = Column(String, nullable=False)  # "shortlisted", "rejected", "unknown"
    feedback_text = Column(Text, nullable=True)
    rating = Column(Integer, nullable=True)  # 1-5
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'predicted_score': self.predicted_score,
            'actual_outcome': self.actual_outcome,
            'feedback_text': self.feedback_text,
            'rating': self.rating,
            'created_at': self.created_at.isoformat(),
        }


# ========== Database Functions ==========

def get_db():
    """Get database session (for dependency injection)"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """Initialize database (create all tables)"""
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully")


def drop_db():
    """Drop all tables (for testing/reset)"""
    Base.metadata.drop_all(bind=engine)
    print("Database dropped successfully")


# ========== Repository Pattern (Data Access) ==========

class AnalysisRepository:
    """Data access layer for analysis records"""
    
    @staticmethod
    def create(db, username: str, score: int, prediction: str, **kwargs):
        """Create new analysis record"""
        db_record = AnalysisRecordDB(
            username=username,
            score=score,
            prediction=prediction,
            confidence=kwargs.get('confidence', 0.0),
            raw_metrics=kwargs.get('raw_metrics'),
            features=kwargs.get('features'),
            shap_values=kwargs.get('shap_values'),
            strengths=kwargs.get('strengths'),
            weaknesses=kwargs.get('weaknesses'),
            recommendations=kwargs.get('recommendations'),
        )
        db.add(db_record)
        db.commit()
        db.refresh(db_record)
        return db_record
    
    @staticmethod
    def get_by_username(db, username: str) -> Optional[AnalysisRecordDB]:
        """Get analysis by username"""
        return db.query(AnalysisRecordDB).filter(
            AnalysisRecordDB.username == username.lower()
        ).first()
    
    @staticmethod
    def get_all(db, skip: int = 0, limit: int = 100):
        """Get all analysis records"""
        return db.query(AnalysisRecordDB).offset(skip).limit(limit).all()
    
    @staticmethod
    def delete(db, username: str):
        """Delete analysis record"""
        db.query(AnalysisRecordDB).filter(
            AnalysisRecordDB.username == username.lower()
        ).delete()
        db.commit()


class UserFeedbackRepository:
    """Data access layer for user feedback"""
    
    @staticmethod
    def create(db, username: str, predicted_score: int, actual_outcome: str, **kwargs):
        """Create new feedback record"""
        db_feedback = UserFeedbackDB(
            username=username,
            predicted_score=predicted_score,
            actual_outcome=actual_outcome,
            feedback_text=kwargs.get('feedback_text'),
            rating=kwargs.get('rating'),
        )
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        return db_feedback
    
    @staticmethod
    def get_for_username(db, username: str):
        """Get feedback for username"""
        return db.query(UserFeedbackDB).filter(
            UserFeedbackDB.username == username.lower()
        ).all()


if __name__ == "__main__":
    init_db()
