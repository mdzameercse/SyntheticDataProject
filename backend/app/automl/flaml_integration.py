import pandas as pd
import numpy as np
from flaml import AutoML
from typing import Dict, Any, Optional
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
import warnings
warnings.filterwarnings('ignore')

class FLAMLIntegration:
    """FLAML AutoML integration for hyperparameter tuning and imbalance correction"""
    
    def __init__(self, time_budget: int = 300, metric: str = "accuracy", task: str = "classification"):
        self.time_budget = time_budget
        self.metric = metric
        self.task = task
        self.automl = None
        self.label_encoder = None
    
    def prepare_data(self, data: pd.DataFrame, target_column: str):
        """Prepare data for AutoML"""
        if target_column not in data.columns:
            raise ValueError(f"Target column '{target_column}' not found")
        
        X = data.drop(columns=[target_column])
        y = data[target_column]
        
        # Handle categorical target
        if y.dtype == 'object' or y.dtype.name == 'category':
            self.label_encoder = LabelEncoder()
            y = pd.Series(self.label_encoder.fit_transform(y))
        
        return X, y
    
    def tune_hyperparameters(self, data: pd.DataFrame, target_column: str,
                           test_size: float = 0.2) -> Dict[str, Any]:
        """Tune hyperparameters using FLAML"""
        X, y = self.prepare_data(data, target_column)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y if self.task == "classification" else None
        )
        
        # Initialize AutoML
        self.automl = AutoML()
        
        # Settings
        settings = {
            "time_budget": self.time_budget,
            "metric": self.metric,
            "task": self.task,
            "verbose": 0,
        }
        
        # Train
        self.automl.fit(X_train=X_train, y_train=y_train, **settings)
        
        # Evaluate
        y_pred = self.automl.predict(X_test)
        accuracy = self.automl.score(X_test, y_test)
        
        # Get best model info
        best_model = self.automl.model.estimator.__class__.__name__
        
        return {
            "best_model": best_model,
            "accuracy": float(accuracy),
            "best_config": self.automl.best_config,
            "training_time": self.automl.best_config_train_time
        }
    
    def correct_imbalance(self, data: pd.DataFrame, target_column: str) -> pd.DataFrame:
        """Correct dataset imbalance using SMOTE-like techniques via FLAML"""
        X, y = self.prepare_data(data, target_column)
        
        # Check for imbalance
        class_counts = y.value_counts()
        imbalance_ratio = class_counts.min() / class_counts.max()
        
        if imbalance_ratio < 0.5:  # Significant imbalance
            # Use FLAML with class_weight='balanced' or resampling
            # For simplicity, we'll use sklearn's resampling
            from sklearn.utils import resample
            
            # Separate classes
            classes = y.unique()
            max_count = class_counts.max()
            
            resampled_dfs = []
            for cls in classes:
                cls_data = data[y == cls] if self.label_encoder is None else data[
                    self.label_encoder.inverse_transform([cls])[0] == data[target_column]
                ]
                
                if len(cls_data) < max_count:
                    # Upsample minority class
                    cls_data_resampled = resample(
                        cls_data,
                        replace=True,
                        n_samples=max_count,
                        random_state=42
                    )
                    resampled_dfs.append(cls_data_resampled)
                else:
                    resampled_dfs.append(cls_data)
            
            balanced_data = pd.concat(resampled_dfs, ignore_index=True)
            return balanced_data.sample(frac=1, random_state=42).reset_index(drop=True)
        
        return data
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance from trained model"""
        if self.automl is None:
            raise ValueError("Model not trained. Call tune_hyperparameters() first.")
        
        try:
            if hasattr(self.automl.model, 'feature_importances_'):
                importances = self.automl.model.feature_importances_
                feature_names = self.automl.feature_names_in_ if hasattr(self.automl, 'feature_names_in_') else None
                
                if feature_names is not None:
                    return dict(zip(feature_names, importances.tolist()))
                else:
                    return {f"feature_{i}": float(imp) for i, imp in enumerate(importances)}
        except:
            return {}






