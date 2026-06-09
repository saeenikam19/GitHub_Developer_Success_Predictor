"""
Database models and Pydantic schemas for API.
"""

from ast import pattern
import json
from datetime import datetime
from typing import Optional, Dict, List
from pydantic import BaseModel, Field, validator


# ========== Pydantic Request/Response Schemas ==========

class AnalysisRequest(BaseModel):
    """Request for analyzing a GitHub profile"""
    username: str = Field(..., description="GitHub username")
    
    @validator('username')
    def username_not_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Username cannot be empty')
        return v.strip().lower()


class PredictionResponse(BaseModel):
    """Prediction response"""
    prediction: str
    probability: float
    confidence: float


class FeatureContribution(BaseModel):
    """Feature contribution to prediction"""
    feature: str
    impact: float
    value: float


class MetricsResponse(BaseModel):
    """GitHub metrics response"""
    followers: int
    following: int
    public_repos: int
    total_stars: int
    total_forks: int
    languages: Dict[str, int]
    account_age_days: int
    pull_requests_created: int
    issues_opened: int


class AnalysisResponse(BaseModel):
    """Complete analysis response"""
    username: str
    score: int = Field(..., description="Score 0-100")
    prediction: str
    confidence: float
    strengths: List[FeatureContribution] = []
    weaknesses: List[FeatureContribution] = []
    recommendations: List[str] = []
    metrics: MetricsResponse = None
    
    class Config:
        json_encoders = {
            dict: lambda v: v,
        }


class RecommendationItem(BaseModel):
    """Single recommendation"""
    feature: str
    message: str
    priority: str = Field(..., pattern='^(high|medium|low)$')
    current_value: float
    target_value: float
    gap: float


class RecommendationsResponse(BaseModel):
    """Recommendations response"""
    username: str
    score: int
    recommendations: List[RecommendationItem] = []
    actionable_steps: List[str] = []
    potential_score_improvement: float
    growth_path: Dict


class FeatureImportanceItem(BaseModel):
    """Feature importance"""
    feature: str
    importance: float


class FeatureImportanceResponse(BaseModel):
    """Feature importance response"""
    total_features: int
    features: List[FeatureImportanceItem] = []


class ModelTrainingResponse(BaseModel):
    """Model training response"""
    status: str
    message: str
    metrics: Optional[Dict] = None


class TechnologyRecommendation(BaseModel):
    """Technology recommendation"""
    technology: str
    current_level: float
    message: str
    action: str


class JobRoleRecommendation(BaseModel):
    """Job role recommendation"""
    role: str
    match_score: float
    key_technologies: List[str]


class ExtendedAnalysisResponse(BaseModel):
    """Extended analysis with job role and tech recommendations"""
    username: str
    score: int
    prediction: str
    confidence: float
    strengths: List[FeatureContribution] = []
    weaknesses: List[FeatureContribution] = []
    recommendations: List[RecommendationItem] = []
    technology_recommendations: List[TechnologyRecommendation] = []
    role_recommendations: List[JobRoleRecommendation] = []
    metrics: MetricsResponse = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    timestamp: datetime


# ========== Database Models (SQLAlchemy) ==========

class AnalysisRecord:
    """Represents a stored analysis record"""
    
    def __init__(
        self,
        username: str,
        score: int,
        prediction: str,
        raw_metrics: Dict,
        features: Dict,
        shap_values: Dict,
        recommendations: List[Dict],
    ):
        self.username = username
        self.score = score
        self.prediction = prediction
        self.raw_metrics = raw_metrics
        self.features = features
        self.shap_values = shap_values
        self.recommendations = recommendations
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'username': self.username,
            'score': self.score,
            'prediction': self.prediction,
            'raw_metrics': self.raw_metrics,
            'features': self.features,
            'shap_values': self.shap_values,
            'recommendations': self.recommendations,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat(),
        }
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2)


class AnalysisCache:
    """Simple in-memory cache for analysis results"""
    
    def __init__(self, max_size: int = 1000):
        self.cache: Dict[str, AnalysisRecord] = {}
        self.max_size = max_size
    
    def get(self, username: str) -> Optional[AnalysisRecord]:
        """Get cached analysis"""
        username = username.lower()
        return self.cache.get(username)
    
    def set(self, record: AnalysisRecord):
        """Cache analysis result"""
        if len(self.cache) >= self.max_size:
            # Simple FIFO eviction
            self.cache.pop(next(iter(self.cache)))
        
        self.cache[record.username.lower()] = record
    
    def clear(self):
        """Clear cache"""
        self.cache.clear()
    
    def size(self) -> int:
        """Get cache size"""
        return len(self.cache)


# ========== Training Data Models ==========

class TrainingDataPoint(BaseModel):
    """Single training data point"""
    username: str
    metrics: Dict
    label: int = Field(..., description="0 or 1")


class TrainingDataset(BaseModel):
    """Training dataset"""
    data_points: List[TrainingDataPoint]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    def to_dataframe(self):
        """Convert to pandas DataFrame"""
        try:
            import pandas as pd
            data = [
                {**point.metrics, 'target': point.label}
                for point in self.data_points
            ]
            return pd.DataFrame(data)
        except ImportError:
            raise ImportError("pandas required for DataFrame conversion")
