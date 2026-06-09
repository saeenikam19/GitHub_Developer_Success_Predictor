"""
Feature Engineering Pipeline
Transforms raw GitHub metrics into ML-ready features.
"""

import logging
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler, MinMaxScaler
import warnings

warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """
    Transforms raw GitHub metrics into engineered features for ML model.
    """
    
    # Technology categories with tech stacks
    TECH_STACKS = {
        "Python": ["python", "ipynb"],
        "JavaScript": ["javascript", "js"],
        "TypeScript": ["typescript", "ts"],
        "Java": ["java"],
        "Go": ["go"],
        "Rust": ["rust"],
        "C": ["c", "h"],
        "CPP": ["c++", "cpp", "cc"],
        "CSharp": ["c#", "csharp", "cs"],
        "Ruby": ["ruby", "rb"],
        "PHP": ["php"],
        "Swift": ["swift"],
        "Kotlin": ["kotlin"],
        "React": ["react", "jsx"],
        "Vue": ["vue"],
        "Angular": ["angular"],
        "Node": ["node", "nodejs"],
        "Django": ["django"],
        "Flask": ["flask"],
        "FastAPI": ["fastapi"],
        "Docker": ["docker", "dockerfile"],
        "Kubernetes": ["kubernetes", "k8s"],
        "TensorFlow": ["tensorflow", "tf"],
        "PyTorch": ["pytorch", "torch"],
        "Pandas": ["pandas", "pd"],
        "NumPy": ["numpy", "np"],
        "Scikit": ["scikit", "sklearn"],
    }
    
    def __init__(self):
        """Initialize feature engineer"""
        self.scaler = StandardScaler()
        self.feature_names = []
    
    def engineer_features(self, metrics: Dict) -> Tuple[Dict, List[str]]:
        """
        Convert raw metrics into engineered features.
        Includes both raw metrics for model and derived features for recommendations.
        
        Args:
            metrics: Dictionary of raw GitHub metrics
            
        Returns:
            Tuple of (features dictionary, feature names list)
        """
        logger.info("Engineering features from metrics")
        
        # Base features matching model training (19 features)
        features = {
            'followers': float(metrics.get('followers', 0)),
            'following': float(metrics.get('following', 0)),
            'public_repos': float(metrics.get('public_repos', 0)),
            'public_gists': float(metrics.get('public_gists', 0)),
            'account_age_days': float(metrics.get('account_age_days', 0)),
            'total_repos': float(metrics.get('total_repos', 0)),
            'total_stars': float(metrics.get('total_stars', 0)),
            'total_forks': float(metrics.get('total_forks', 0)),
            'avg_stars': float(metrics.get('avg_stars', 0)),
            'repos_with_stars': float(metrics.get('repos_with_stars', 0)),
            'repos_with_description': float(metrics.get('repos_with_description', 0)),
            'total_commits': float(metrics.get('total_commits', 0)),
            'pull_requests_created': float(metrics.get('pull_requests_created', 0)),
            'issues_opened': float(metrics.get('issues_opened', 0)),
            'pushes': float(metrics.get('pushes', 0)),
            'days_since_last_update': float(metrics.get('days_since_last_update', 0)),
            'recent_activity_count': float(metrics.get('recent_activity_count', 0)),
            'profile_completeness': float(metrics.get('profile_completeness', 0)),
            'language_diversity': float(metrics.get('language_diversity', 0)),
        }
        
        # Add derived skill metrics for job role recommendations
        # Repository quality: percentage of repos with stars
        total_repos = features['total_repos'] or 1
        features['repository_quality'] = min(1.0, features['repos_with_stars'] / total_repos)
        
        # Star attraction: normalized avg stars
        features['star_attraction'] = min(1.0, features['avg_stars'] / 10)
        
        # Documentation habit: percentage of repos with descriptions
        features['documentation_habit'] = min(1.0, features['repos_with_description'] / total_repos)
        
        # Community impact: normalized followers
        features['community_impact'] = min(1.0, features['followers'] / 100)
        
        # Overall activity: normalized sum of contributions
        total_activity = features['total_commits'] + features['pull_requests_created'] + features['issues_opened'] + features['pushes']
        features['overall_activity'] = min(1.0, total_activity / 1000)
        
        # Follower ratio for recommendations
        following = features['following'] or 1
        features['follower_ratio'] = min(1.0, features['followers'] / following) if following > 0 else 0
        
        # Repository productivity: repos per year
        years = max(1, features['account_age_days'] / 365)
        features['repository_productivity'] = min(1.0, features['total_repos'] / years / 10)
        
        # Pull request activity
        features['pull_request_activity'] = min(1.0, features['pull_requests_created'] / (total_repos or 1))
        
        # Issue engagement
        features['issue_engagement'] = min(1.0, features['issues_opened'] / (total_repos or 1))
        
        # Activity recency (inverted days since update, normalized)
        features['activity_recency'] = max(0, min(1.0, 1 - (features['days_since_last_update'] / 365)))
        
        # Technology features (based on language diversity and diversity level)
        languages = metrics.get('languages', {})
        lang_lower = {k.lower(): v for k, v in languages.items()}
        
        # Check for key technologies
        features['tech_Python'] = min(1.0, lang_lower.get('python', 0) / 3) if languages else 0.5
        features['tech_JavaScript'] = min(1.0, lang_lower.get('javascript', 0) / 3) if languages else 0.3
        features['tech_TypeScript'] = min(1.0, lang_lower.get('typescript', 0) / 3) if languages else 0.2
        features['tech_React'] = 0.5 if 'react' in ' '.join(str(m).lower() for m in metrics.values()) else 0.2
        features['tech_Docker'] = 0.5 if 'docker' in ' '.join(str(m).lower() for m in metrics.values()) else 0.1
        features['tech_Kubernetes'] = 0.3 if 'kubernetes' in ' '.join(str(m).lower() for m in metrics.values()) else 0.1
        features['tech_TensorFlow'] = 0.3 if 'tensorflow' in ' '.join(str(m).lower() for m in metrics.values()) else 0.1
        features['tech_PyTorch'] = 0.3 if 'pytorch' in ' '.join(str(m).lower() for m in metrics.values()) else 0.1
        
        self.feature_names = sorted(features.keys())
        
        return features, self.feature_names
    
    def features_to_array(self, features: Dict) -> np.ndarray:
        """
        Convert feature dictionary to numpy array for model prediction.
        Only includes the 19 base features used in model training.
        
        Args:
            features: Dictionary of engineered features
            
        Returns:
            Numpy array of features in consistent order (19 base features only)
        """
        # These are the 19 base features the model was trained on
        base_feature_names = [
            'followers', 'following', 'public_repos', 'public_gists',
            'account_age_days', 'total_repos', 'total_stars', 'total_forks',
            'avg_stars', 'repos_with_stars', 'repos_with_description',
            'total_commits', 'pull_requests_created', 'issues_opened',
            'pushes', 'days_since_last_update', 'recent_activity_count',
            'profile_completeness', 'language_diversity'
        ]
        
        return np.array([features.get(name, 0) for name in base_feature_names]).reshape(1, -1)
    
    def features_to_dataframe(self, features_list: List[Dict]) -> pd.DataFrame:
        """
        Convert list of feature dictionaries to DataFrame.
        
        Args:
            features_list: List of feature dictionaries
            
        Returns:
            Pandas DataFrame
        """
        df = pd.DataFrame(features_list)
        return df[self.feature_names]
    
    @staticmethod
    def _safe_divide(numerator: float, denominator: float, default: float = 0) -> float:
        """Safely divide two numbers"""
        return numerator / denominator if denominator != 0 else default
    
    @staticmethod
    def _normalize_value(value: float, min_val: float = 0, max_val: float = 1) -> float:
        """Min-max normalization to [0, 1]"""
        if max_val == min_val:
            return 0
        return max(0, min(1, (value - min_val) / (max_val - min_val)))
    
    @staticmethod
    def _calculate_diversity(languages: Dict) -> float:
        """
        Calculate Shannon entropy of language diversity.
        Returns value in [0, 1] where 1 is maximum diversity.
        """
        if not languages:
            return 0
        
        total = sum(languages.values())
        if total == 0:
            return 0
        
        # Shannon entropy
        entropy = 0
        for count in languages.values():
            if count > 0:
                p = count / total
                entropy -= p * np.log2(p)
        
        # Normalize by max entropy (log2 of unique languages)
        max_entropy = np.log2(min(len(languages), 10))  # Cap at 10
        return entropy / max_entropy if max_entropy > 0 else 0


def create_training_dataframe(metrics_list: List[Dict], labels: List[int]) -> pd.DataFrame:
    """
    Create training DataFrame from raw metrics.
    
    Args:
        metrics_list: List of metrics dictionaries
        labels: List of labels (0 or 1)
        
    Returns:
        DataFrame with engineered features and labels
    """
    logger.info(f"Creating training DataFrame with {len(metrics_list)} samples")
    
    engineer = FeatureEngineer()
    features_list = []
    
    for metrics in metrics_list:
        features, _ = engineer.engineer_features(metrics)
        features_list.append(features)
    
    df = engineer.features_to_dataframe(features_list)
    df["target"] = labels
    
    logger.info(f"DataFrame shape: {df.shape}")
    logger.info(f"Feature columns: {len(df.columns) - 1}")
    
    return df
