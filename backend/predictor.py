"""
Prediction and SHAP Explainability Service
Generates predictions and SHAP-based explanations for model decisions.
"""

import logging
from typing import Dict, List, Tuple, Any
import numpy as np
import pandas as pd
import xgboost as xgb
import shap
import json

logger = logging.getLogger(__name__)


class Predictor:
    """
    Makes predictions and generates SHAP explanations.
    """
    
    SHORTLIST_THRESHOLD = 0.5  # Probability threshold for shortlisting
    
    def __init__(self, model: xgb.XGBClassifier, feature_names: List[str]):
        """
        Initialize predictor.
        
        Args:
            model: Trained XGBoost model
            feature_names: List of feature names in correct order
        """
        self.model = model
        self.feature_names = feature_names
        self.explainer = None
        self._initialize_explainer()
    
    def _initialize_explainer(self):
        """Initialize SHAP explainer"""
        try:
            # Use tree explainer for XGBoost
            self.explainer = shap.TreeExplainer(self.model)
            logger.info("SHAP TreeExplainer initialized")
        except Exception as e:
            logger.warning(f"Failed to initialize SHAP explainer: {e}")
            self.explainer = None
    
    def predict(self, features: np.ndarray) -> Dict[str, Any]:
        """
        Make prediction with probability.
        
        Args:
            features: Feature array (1D or 2D)
            
        Returns:
            Dictionary with prediction results
        """
        if features.ndim == 1:
            features = features.reshape(1, -1)
        
        probability = self.model.predict_proba(features)[0, 1]
        prediction = 1 if probability >= self.SHORTLIST_THRESHOLD else 0
        
        return {
            'prediction': int(prediction),
            'probability': float(probability),
            'confidence': float(max(probability, 1 - probability)),
            'label': 'Likely Shortlisted' if prediction == 1 else 'May Not Be Shortlisted'
        }
    
    def explain_prediction(
        self,
        features: Dict[str, float],
        top_k: int = 10
    ) -> Dict[str, Any]:
        """
        Generate SHAP explanation for prediction.
        
        Args:
            features: Dictionary of engineered features (includes base + derived)
            top_k: Number of top features to return
            
        Returns:
            Dictionary with SHAP explanation data
        """
        # The model feature names are the 19 base features
        # Convert features dict to array using only model feature names
        feature_array = np.array([features.get(name, 0) for name in self.feature_names])
        feature_array = feature_array.reshape(1, -1)
        
        # Get prediction
        pred_result = self.predict(feature_array)
        
        explanation = {
            'prediction': pred_result,
            'feature_values': {name: features.get(name, 0) for name in self.feature_names},
        }
        
        # Generate SHAP values if explainer is available
        if self.explainer is not None:
            try:
                shap_values = self.explainer.shap_values(feature_array)
                
                # Handle both single and multiple output formats
                if isinstance(shap_values, list):
                    shap_values = shap_values[1]  # Get positive class
                
                # Get base value
                base_value = self.explainer.expected_value
                if isinstance(base_value, list):
                    base_value = base_value[1]
                
                explanation['base_value'] = float(base_value)
                
                # Create feature contribution mapping
                contributions = {}
                for i, feature_name in enumerate(self.feature_names):
                    contributions[feature_name] = float(shap_values[0, i])
                
                # Sort by absolute value
                sorted_contrib = sorted(
                    contributions.items(),
                    key=lambda x: abs(x[1]),
                    reverse=True
                )
                
                explanation['feature_contributions'] = dict(sorted_contrib[:top_k])
                explanation['all_contributions'] = contributions
                
                # Categorize as strengths and weaknesses
                explanation['strengths'] = [
                    (name, value) for name, value in sorted_contrib
                    if value > 0
                ][:top_k // 2]
                
                explanation['weaknesses'] = [
                    (name, value) for name, value in sorted_contrib
                    if value < 0
                ][:top_k // 2]
                
            except Exception as e:
                logger.warning(f"SHAP explanation failed: {e}")
                explanation['shap_error'] = str(e)
        
        return explanation


class PredictionResult:
    """
    Represents a complete prediction result with explanations.
    """
    
    def __init__(
        self,
        username: str,
        prediction_dict: Dict,
        explanation_dict: Dict,
        recommendations: List[str],
        raw_metrics: Dict = None
    ):
        """
        Initialize prediction result.
        
        Args:
            username: GitHub username
            prediction_dict: Prediction from model
            explanation_dict: SHAP explanation
            recommendations: List of recommendations
            raw_metrics: Raw GitHub metrics (optional)
        """
        self.username = username
        self.prediction = prediction_dict
        self.explanation = explanation_dict
        self.recommendations = recommendations
        self.raw_metrics = raw_metrics or {}
    
    def to_dict(self) -> Dict:
        """Convert result to dictionary"""
        return {
            'username': self.username,
            'score': int(self.prediction['probability'] * 100),
            'prediction': self.prediction['label'],
            'confidence': float(self.prediction['confidence']),
            'strengths': [
                {
                    'feature': name.replace('_', ' ').title(),
                    'impact': float(value),
                    'value': self.explanation['feature_values'].get(name, 0)
                }
                for name, value in self.explanation.get('strengths', [])
            ],
            'weaknesses': [
                {
                    'feature': name.replace('_', ' ').title(),
                    'impact': float(value),
                    'value': self.explanation['feature_values'].get(name, 0)
                }
                for name, value in self.explanation.get('weaknesses', [])
            ],
            'recommendations': self.recommendations,
            'metrics': self._format_metrics()
        }
    
    def _format_metrics(self) -> Dict:
        """Format raw metrics for display"""
        if not self.raw_metrics:
            return {}
        
        return {
            'followers': self.raw_metrics.get('followers', 0),
            'following': self.raw_metrics.get('following', 0),
            'public_repos': self.raw_metrics.get('public_repos', 0),
            'total_stars': self.raw_metrics.get('total_stars', 0),
            'total_forks': self.raw_metrics.get('total_forks', 0),
            'languages': self.raw_metrics.get('languages', {}),
            'account_age_days': self.raw_metrics.get('account_age_days', 0),
            'pull_requests_created': self.raw_metrics.get('pull_requests_created', 0),
            'issues_opened': self.raw_metrics.get('issues_opened', 0),
        }
    
    def to_json_serializable(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), indent=2, default=str)


class FeatureContributionAnalyzer:
    """
    Analyzes feature contributions to predictions.
    """
    
    @staticmethod
    def get_top_features(
        contribution_dict: Dict[str, float],
        top_k: int = 5
    ) -> Tuple[List[Tuple[str, float]], List[Tuple[str, float]]]:
        """
        Get top positive and negative contributing features.
        
        Args:
            contribution_dict: Dictionary of feature contributions
            top_k: Number of top features to return
            
        Returns:
            Tuple of (positive contributions, negative contributions)
        """
        sorted_contrib = sorted(
            contribution_dict.items(),
            key=lambda x: x[1],
            reverse=True
        )
        
        positive = [item for item in sorted_contrib if item[1] > 0][:top_k]
        negative = [item for item in sorted_contrib if item[1] < 0][-top_k:]
        negative = [(name, -value) for name, value in negative]  # Show as positive numbers
        
        return positive, negative
    
    @staticmethod
    def explain_prediction_text(
        positive_features: List[Tuple[str, float]],
        negative_features: List[Tuple[str, float]],
        score: float
    ) -> Dict[str, str]:
        """
        Generate human-readable explanation of prediction.
        
        Args:
            positive_features: List of positive contributing features
            negative_features: List of negative contributing features
            score: Prediction score (0-100)
            
        Returns:
            Dictionary with text explanations
        """
        explanations = {
            'summary': f"Developer profile analysis shows a {score}% likelihood of being shortlisted.",
            'strengths_text': "",
            'weaknesses_text': "",
            'overall_assessment': ""
        }
        
        if positive_features:
            strengths_list = ", ".join([
                f"{name.replace('_', ' ').title()}"
                for name, _ in positive_features[:3]
            ])
            explanations['strengths_text'] = f"Strong areas: {strengths_list}"
        
        if negative_features:
            weaknesses_list = ", ".join([
                f"{name.replace('_', ' ').title()}"
                for name, _ in negative_features[:3]
            ])
            explanations['weaknesses_text'] = f"Areas for improvement: {weaknesses_list}"
        
        if score >= 75:
            explanations['overall_assessment'] = "Excellent candidate with strong profile indicators."
        elif score >= 60:
            explanations['overall_assessment'] = "Good profile with potential. Focus on recommended improvements."
        elif score >= 40:
            explanations['overall_assessment'] = "Fair profile. Following recommendations could improve prospects significantly."
        else:
            explanations['overall_assessment'] = "Profile needs substantial improvement. Consider the recommendations."
        
        return explanations
