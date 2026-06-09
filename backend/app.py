"""
GitHub Developer Success Predictor API
Main FastAPI application with endpoints for analysis, training, and explanations.
"""

import logging
import os
from datetime import datetime
from typing import Optional
from fastapi.responses import JSONResponse
from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

from github_service import GitHubService, GitHubServiceError
from feature_engineering import FeatureEngineer, create_training_dataframe
from model_training import ModelTrainer, generate_sample_dataset
from predictor import Predictor, PredictionResult, FeatureContributionAnalyzer
from recommendation_engine import RecommendationEngine, JobRoleRecommender
from schemas import (
    AnalysisRequest, AnalysisResponse, RecommendationsResponse,
    FeatureImportanceResponse, FeatureImportanceItem, ModelTrainingResponse,
    HealthResponse, FeatureContribution, MetricsResponse, ExtendedAnalysisResponse,
    AnalysisCache
)

# Load environment variables
load_dotenv()

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# FastAPI app setup
app = FastAPI(
    title="GitHub Developer Success Predictor",
    description="Predict developer job shortlisting probability using GitHub profile",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")
MODEL_CACHE = {}
ANALYSIS_CACHE = AnalysisCache()
FEATURE_ENGINEER = FeatureEngineer()


# ========== Helper Functions ==========

def load_model():
    """Load trained model"""
    global MODEL_CACHE
    
    if not MODEL_CACHE:
        try:
            model, feature_names = ModelTrainer.load_model()
            MODEL_CACHE = {'model': model, 'feature_names': feature_names}
            logger.info("Model loaded successfully")
        except FileNotFoundError:
            logger.warning("Model not found. Please train the model first.")
            raise HTTPException(
                status_code=400,
                detail="Model not trained yet. Please POST /train to train the model."
            )
    
    return MODEL_CACHE['model'], MODEL_CACHE['feature_names']


# ========== Health & Status Endpoints ==========

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    model_loaded = bool(MODEL_CACHE)
    return HealthResponse(
        status="healthy" if model_loaded else "model_not_loaded",
        version="1.0.0",
        timestamp=datetime.utcnow()
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "GitHub Developer Success Predictor API",
        "docs": "/docs",
        "redoc": "/redoc"
    }


# ========== Analysis Endpoints ==========

@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_profile(request: AnalysisRequest):
    """
    Analyze GitHub profile and generate prediction.
    
    - **username**: GitHub username
    
    Returns:
    - Score (0-100)
    - Prediction (Likely Shortlisted / May Not Be Shortlisted)
    - Strengths and weaknesses
    - Recommendations
    """
    username = request.username
    logger.info(f"Analyzing profile: {username}")
    
    try:
        # Check cache
        cached = ANALYSIS_CACHE.get(username)
        if cached:
            logger.info(f"Using cached analysis for {username}")
            return AnalysisResponse(**cached.to_dict())
        
        # Fetch GitHub metrics
        github_service = GitHubService(token=GITHUB_TOKEN)
        raw_metrics = github_service.calculate_profile_metrics(username)
        logger.info(f"Fetched metrics for {username}")
        
        # Engineer features
        features, feature_names = FEATURE_ENGINEER.engineer_features(raw_metrics)
        feature_array = FEATURE_ENGINEER.features_to_array(features)
        logger.info(f"Engineered {len(features)} features")
        
        # Load model and predict
        model, model_feature_names = load_model()
        predictor = Predictor(model, model_feature_names)
        
        # Get prediction
        pred_result = predictor.predict(feature_array)
        
        # Get explanation
        explanation = predictor.explain_prediction(features, top_k=10)
        
        # Get recommendations
        rec_engine = RecommendationEngine(score=pred_result['probability'] * 100)
        recommendations = rec_engine.generate_recommendations(features, pred_result)
        rec_steps = rec_engine.get_actionable_steps(recommendations)
        
        # Format response
        strengths = [
            FeatureContribution(
                feature=name.replace('_', ' ').title(),
                impact=float(value),
                value=explanation['feature_values'].get(name, 0)
            )
            for name, value in explanation.get('strengths', [])
        ]
        
        weaknesses = [
            FeatureContribution(
                feature=name.replace('_', ' ').title(),
                impact=float(value),
                value=explanation['feature_values'].get(name, 0)
            )
            for name, value in explanation.get('weaknesses', [])
        ]
        
        metrics_response = MetricsResponse(
            followers=raw_metrics.get('followers', 0),
            following=raw_metrics.get('following', 0),
            public_repos=raw_metrics.get('public_repos', 0),
            total_stars=raw_metrics.get('total_stars', 0),
            total_forks=raw_metrics.get('total_forks', 0),
            languages=raw_metrics.get('languages', {}),
            account_age_days=raw_metrics.get('account_age_days', 0),
            pull_requests_created=raw_metrics.get('pull_requests_created', 0),
            issues_opened=raw_metrics.get('issues_opened', 0),
        )
        
        response = AnalysisResponse(
            username=username,
            score=int(pred_result['probability'] * 100),
            prediction=pred_result['label'],
            confidence=float(pred_result['confidence']),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=rec_steps,
            metrics=metrics_response
        )
        
        # Cache result
        from schemas import AnalysisRecord
        cache_record = AnalysisRecord(
            username=username,
            score=response.score,
            prediction=response.prediction,
            raw_metrics=raw_metrics,
            features=features,
            shap_values=explanation.get('all_contributions', {}),
            recommendations=[r.dict() for r in recommendations]
        )
        ANALYSIS_CACHE.set(cache_record)
        
        logger.info(f"Analysis complete for {username}: {response.score}%")
        return response
        
    except GitHubServiceError as e:
        logger.error(f"GitHub service error: {e}")
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Error analyzing profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/analyze/extended", response_model=ExtendedAnalysisResponse)
async def analyze_profile_extended(request: AnalysisRequest):
    """
    Extended analysis with job role and technology recommendations.
    """
    username = request.username
    logger.info(f"Extended analysis for: {username}")
    
    try:
        # Get base analysis
        github_service = GitHubService(token=GITHUB_TOKEN)
        raw_metrics = github_service.calculate_profile_metrics(username)
        
        # Engineer features
        features, _ = FEATURE_ENGINEER.engineer_features(raw_metrics)
        feature_array = FEATURE_ENGINEER.features_to_array(features)
        
        # Load model and predict
        model, model_feature_names = load_model()
        predictor = Predictor(model, model_feature_names)
        pred_result = predictor.predict(feature_array)
        explanation = predictor.explain_prediction(features, top_k=10)
        
        # Get recommendations
        rec_engine = RecommendationEngine(score=pred_result['probability'] * 100)
        recommendations = rec_engine.generate_recommendations(features, pred_result)
        
        # Get technology recommendations
        tech_recs = rec_engine.get_technology_recommendations(
            raw_metrics.get('languages', {}),
            features
        )
        
        # Get role recommendations
        role_recommender = JobRoleRecommender()
        role_recs = role_recommender.recommend_roles(
            features,
            pred_result['probability'] * 100
        )
        
        # Build response
        strengths = [
            FeatureContribution(
                feature=name.replace('_', ' ').title(),
                impact=float(value),
                value=explanation['feature_values'].get(name, 0)
            )
            for name, value in explanation.get('strengths', [])
        ]
        
        weaknesses = [
            FeatureContribution(
                feature=name.replace('_', ' ').title(),
                impact=float(value),
                value=explanation['feature_values'].get(name, 0)
            )
            for name, value in explanation.get('weaknesses', [])
        ]
        
        metrics_response = MetricsResponse(
            followers=raw_metrics.get('followers', 0),
            following=raw_metrics.get('following', 0),
            public_repos=raw_metrics.get('public_repos', 0),
            total_stars=raw_metrics.get('total_stars', 0),
            total_forks=raw_metrics.get('total_forks', 0),
            languages=raw_metrics.get('languages', {}),
            account_age_days=raw_metrics.get('account_age_days', 0),
            pull_requests_created=raw_metrics.get('pull_requests_created', 0),
            issues_opened=raw_metrics.get('issues_opened', 0),
        )
        
        from schemas import TechnologyRecommendation, JobRoleRecommendation
        
        tech_recs_response = [
            TechnologyRecommendation(**rec) for rec in tech_recs
        ]
        
        role_recs_response = [
            JobRoleRecommendation(**rec) for rec in role_recs
        ]
        
        response = ExtendedAnalysisResponse(
            username=username,
            score=int(pred_result['probability'] * 100),
            prediction=pred_result['label'],
            confidence=float(pred_result['confidence']),
            strengths=strengths,
            weaknesses=weaknesses,
            recommendations=[],
            technology_recommendations=tech_recs_response,
            role_recommendations=role_recs_response,
            metrics=metrics_response
        )
        
        logger.info(f"Extended analysis complete for {username}")
        return response
        
    except Exception as e:
        logger.error(f"Error in extended analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== Recommendations Endpoints ==========

@app.get("/recommendations/{username}", response_model=RecommendationsResponse)
async def get_recommendations(username: str):
    """
    Get detailed recommendations for improvement.
    """
    logger.info(f"Getting recommendations for: {username}")
    
    try:
        # Fetch and analyze
        github_service = GitHubService(token=GITHUB_TOKEN)
        raw_metrics = github_service.calculate_profile_metrics(username)
        
        features, _ = FEATURE_ENGINEER.engineer_features(raw_metrics)
        feature_array = FEATURE_ENGINEER.features_to_array(features)
        
        model, _ = load_model()
        predictor = Predictor(model, _)
        pred_result = predictor.predict(feature_array)
        
        score = pred_result['probability'] * 100
        
        # Generate recommendations
        rec_engine = RecommendationEngine(score=score)
        recommendations = rec_engine.generate_recommendations(features, pred_result)
        steps = rec_engine.get_actionable_steps(recommendations)
        potential_improvement = rec_engine.estimate_score_improvement(recommendations)
        growth_path = rec_engine.get_growth_path(score)
        
        from schemas import RecommendationItem
        
        response = RecommendationsResponse(
            username=username,
            score=int(score),
            recommendations=[RecommendationItem(**r) for r in recommendations],
            actionable_steps=steps,
            potential_score_improvement=float(potential_improvement),
            growth_path=growth_path
        )
        
        logger.info(f"Recommendations generated for {username}")
        return response
        
    except Exception as e:
        logger.error(f"Error getting recommendations: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== Model Management Endpoints ==========

@app.post("/train", response_model=ModelTrainingResponse)
async def train_model(background_tasks: BackgroundTasks):
    """
    Train model with synthetic dataset.
    This runs in background to avoid timeout.
    """
    logger.info("Training model...")
    
    def train_task():
        try:
            # Generate synthetic data
            df = generate_sample_dataset(n_samples=500)
            
            # Train model
            trainer = ModelTrainer()
            results = trainer.train(df, tune_hyperparams=False)
            
            # Save model
            trainer.save_model()
            
            # Update cache
            global MODEL_CACHE
            MODEL_CACHE = {'model': trainer.model, 'feature_names': trainer.feature_names}
            
            logger.info("Model training completed successfully")
        except Exception as e:
            logger.error(f"Model training failed: {e}")
    
    background_tasks.add_task(train_task)
    
    return ModelTrainingResponse(
        status="training",
        message="Model training started. This may take a few minutes."
    )


@app.get("/feature-importance", response_model=FeatureImportanceResponse)
async def get_feature_importance():
    """
    Get feature importance from trained model.
    """
    logger.info("Getting feature importance...")
    
    try:
        model, feature_names = load_model()
        
        # Get importances
        importances = model.feature_importances_
        importance_dict = dict(zip(feature_names, importances))
        
        # Sort by importance
        sorted_importance = sorted(
            importance_dict.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        features = [
            FeatureImportanceItem(
                feature=name,
                importance=float(value)
            )
            for name, value in sorted_importance
        ]
        
        response = FeatureImportanceResponse(
            total_features=len(feature_names),
            features=features
        )
        
        logger.info(f"Returned {len(features)} features")
        return response
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting feature importance: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== Error Handlers ==========

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    logger.error(f"HTTP Exception: {exc.detail}")

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )