"""
Model Training Pipeline
Trains XGBoost classifier and evaluates performance.
"""

import logging
import pickle
import os
from typing import Dict, Tuple
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.metrics import (
    classification_report, confusion_matrix, roc_auc_score,
    roc_curve, precision_recall_curve, f1_score
)
import xgboost as xgb
import joblib

logger = logging.getLogger(__name__)

# Model paths
MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "models")
os.makedirs(MODEL_DIR, exist_ok=True)

MODEL_PATH = os.path.join(MODEL_DIR, "xgboost_model.pkl")
FEATURE_NAMES_PATH = os.path.join(MODEL_DIR, "feature_names.pkl")
SCALER_PATH = os.path.join(MODEL_DIR, "scaler.pkl")


class ModelTrainer:
    """
    Trains and evaluates XGBoost model for developer prediction.
    """
    
    # XGBoost hyperparameters for binary classification
    DEFAULT_PARAMS = {
        'objective': 'binary:logistic',
        'max_depth': 6,
        'learning_rate': 0.05,
        'n_estimators': 200,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'min_child_weight': 1,
        'gamma': 0,
        'reg_alpha': 0,
        'reg_lambda': 1,
        'random_state': 42,
        'eval_metric': 'logloss',
        'tree_method': 'hist',
        'verbosity': 0
    }
    
    def __init__(self, params: Dict = None):
        """
        Initialize model trainer.
        
        Args:
            params: XGBoost parameters (uses defaults if None)
        """
        self.params = params or self.DEFAULT_PARAMS.copy()
        self.model = None
        self.feature_names = None
        self.scaler = None
        self.results = {}
    
    def train(
        self,
        df: pd.DataFrame,
        test_size: float = 0.2,
        random_state: int = 42,
        tune_hyperparams: bool = False
    ) -> Dict:
        """
        Train XGBoost model.
        
        Args:
            df: DataFrame with features and 'target' column
            test_size: Proportion of data for testing
            random_state: Random seed
            tune_hyperparams: Whether to perform hyperparameter tuning
            
        Returns:
            Dictionary with training results
        """
        logger.info(f"Training model on {len(df)} samples")
        
        # Extract features and target
        self.feature_names = [col for col in df.columns if col != 'target']
        X = df[self.feature_names].values
        y = df['target'].values
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=random_state,
            stratify=y
        )
        
        logger.info(f"Training set: {len(X_train)}, Test set: {len(X_test)}")
        logger.info(f"Class distribution: {np.bincount(y_train)}")
        
        # Hyperparameter tuning if requested
        if tune_hyperparams:
            logger.info("Performing hyperparameter tuning...")
            self.model = self._tune_hyperparameters(X_train, y_train)
        else:
            # Train with default parameters
            self.model = xgb.XGBClassifier(**self.params)
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_test, y_test)],
                verbose=False
            )
        
        # Evaluate
        self.results = self._evaluate(self.model, X_train, X_test, y_train, y_test)
        
        logger.info(f"Model trained. ROC-AUC: {self.results['test_roc_auc']:.3f}")
        
        return self.results
    
    def _tune_hyperparameters(self, X_train, y_train):
        """
        Perform GridSearchCV for hyperparameter tuning.
        
        Args:
            X_train: Training features
            y_train: Training labels
            
        Returns:
            Trained XGBoost model
        """
        param_grid = {
            'max_depth': [5, 6, 7],
            'learning_rate': [0.01, 0.05, 0.1],
            'n_estimators': [100, 200],
            'subsample': [0.7, 0.8, 0.9],
            'colsample_bytree': [0.7, 0.8, 0.9],
        }
        
        base_model = xgb.XGBClassifier(
            objective='binary:logistic',
            random_state=42,
            verbosity=0
        )
        
        grid_search = GridSearchCV(
            base_model,
            param_grid,
            cv=5,
            scoring='roc_auc',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        logger.info(f"Best parameters: {grid_search.best_params_}")
        logger.info(f"Best CV score: {grid_search.best_score_:.3f}")
        
        return grid_search.best_estimator_
    
    def _evaluate(self, model, X_train, X_test, y_train, y_test) -> Dict:
        """
        Evaluate model performance.
        
        Args:
            model: Trained model
            X_train: Training features
            X_test: Test features
            y_train: Training labels
            y_test: Test labels
            
        Returns:
            Dictionary with evaluation metrics
        """
        # Predictions
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        y_pred_proba_test = model.predict_proba(X_test)[:, 1]
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='roc_auc')
        
        results = {
            'train_accuracy': (y_pred_train == y_train).mean(),
            'test_accuracy': (y_pred_test == y_test).mean(),
            'train_f1': f1_score(y_train, y_pred_train),
            'test_f1': f1_score(y_test, y_pred_test),
            'test_roc_auc': roc_auc_score(y_test, y_pred_proba_test),
            'cv_roc_auc_mean': cv_scores.mean(),
            'cv_roc_auc_std': cv_scores.std(),
            'classification_report': classification_report(y_test, y_pred_test),
            'confusion_matrix': confusion_matrix(y_test, y_pred_test).tolist(),
        }
        
        logger.info("\n" + results['classification_report'])
        
        return results
    
    def save_model(self, path: str = MODEL_PATH) -> str:
        """
        Save trained model to disk.
        
        Args:
            path: Path to save model
            
        Returns:
            Path where model was saved
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        os.makedirs(os.path.dirname(path), exist_ok=True)
        joblib.dump(self.model, path)
        joblib.dump(self.feature_names, FEATURE_NAMES_PATH)
        
        logger.info(f"Model saved to {path}")
        return path
    
    @staticmethod
    def load_model(path: str = MODEL_PATH) -> Tuple['xgb.XGBClassifier', list]:
        """
        Load trained model from disk.
        
        Args:
            path: Path to saved model
            
        Returns:
            Tuple of (model, feature_names)
        """
        if not os.path.exists(path):
            raise FileNotFoundError(f"Model not found at {path}")
        
        model = joblib.load(path)
        feature_names = joblib.load(FEATURE_NAMES_PATH)
        
        logger.info(f"Model loaded from {path}")
        return model, feature_names
    
    def get_feature_importance(self) -> Dict[str, float]:
        """
        Get feature importance from trained model.
        
        Returns:
            Dictionary mapping feature names to importance scores
        """
        if self.model is None:
            raise ValueError("Model not trained yet")
        
        importances = self.model.feature_importances_
        feature_importance_dict = dict(zip(self.feature_names, importances))
        
        # Sort by importance
        return dict(sorted(
            feature_importance_dict.items(),
            key=lambda x: x[1],
            reverse=True
        ))


def generate_sample_dataset(n_samples: int = 500, random_state: int = 42) -> pd.DataFrame:
    """
    Generate synthetic training data for model testing.
    
    Args:
        n_samples: Number of samples to generate
        random_state: Random seed
        
    Returns:
        DataFrame with synthetic metrics and labels
    """
    np.random.seed(random_state)
    logger.info(f"Generating synthetic dataset with {n_samples} samples")
    
    data = {
        'followers': np.random.exponential(20, n_samples),
        'following': np.random.exponential(30, n_samples),
        'public_repos': np.random.exponential(10, n_samples),
        'public_gists': np.random.exponential(5, n_samples),
        'account_age_days': np.random.exponential(1000, n_samples),
        'total_repos': np.random.exponential(15, n_samples),
        'total_stars': np.random.exponential(50, n_samples),
        'total_forks': np.random.exponential(20, n_samples),
        'avg_stars': np.random.exponential(5, n_samples),
        'repos_with_stars': np.random.exponential(5, n_samples),
        'repos_with_description': np.random.exponential(5, n_samples),
        'total_commits': np.random.exponential(500, n_samples),
        'pull_requests_created': np.random.exponential(10, n_samples),
        'issues_opened': np.random.exponential(5, n_samples),
        'pushes': np.random.exponential(50, n_samples),
        'days_since_last_update': np.random.exponential(30, n_samples),
        'recent_activity_count': np.random.exponential(10, n_samples),
        'profile_completeness': np.random.uniform(20, 100, n_samples),
        'language_diversity': np.random.uniform(0, 1, n_samples),
    }
    
    df = pd.DataFrame(data)
    
    # Generate labels based on features (simulate correlation)
    X = df.values
    weights = np.random.randn(X.shape[1])
    scores = X @ weights
    df['target'] = (scores > np.percentile(scores, 40)).astype(int)
    
    logger.info(f"Dataset created. Shape: {df.shape}")
    logger.info(f"Label distribution: {df['target'].value_counts().to_dict()}")
    
    return df
