import numpy as np
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from scipy import stats
from typing import Dict, Any, Optional, Tuple
from app.privacy.privacy_filter import PrivacyFilter

class EvaluationMetrics:
    """Evaluation metrics for synthetic data"""
    
    def __init__(self):
        self.privacy_filter = PrivacyFilter()
    
    def calculate_all_metrics(self, real_data: pd.DataFrame, 
                            synthetic_data: pd.DataFrame,
                            target_column: Optional[str] = None) -> Dict[str, Any]:
        """Calculate all evaluation metrics"""
        metrics = {}
        
        # Statistical similarity
        metrics["statistical_similarity"] = self.calculate_statistical_similarity(
            real_data, synthetic_data
        )
        
        # Privacy score
        self.privacy_filter.fit(real_data)
        metrics["privacy_score"] = self.privacy_filter.calculate_privacy_score(synthetic_data)
        
        # Downstream ML accuracy (if target column provided)
        if target_column and target_column in real_data.columns:
            metrics["accuracy"] = self.calculate_downstream_accuracy(
                real_data, synthetic_data, target_column
            )
        else:
            metrics["accuracy"] = None
        
        return metrics
    
    def calculate_statistical_similarity(self, real_data: pd.DataFrame,
                                       synthetic_data: pd.DataFrame) -> float:
        """Calculate statistical similarity between real and synthetic data"""
        # Ensure same columns
        common_cols = set(real_data.columns) & set(synthetic_data.columns)
        if not common_cols:
            return 0.0
        
        real_subset = real_data[list(common_cols)]
        synthetic_subset = synthetic_data[list(common_cols)]
        
        # For numeric columns
        numeric_cols = real_subset.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) == 0:
            return 0.5  # Default similarity for non-numeric
        
        similarities = []
        
        for col in numeric_cols:
            real_col = real_subset[col].dropna()
            synthetic_col = synthetic_subset[col].dropna()
            
            if len(real_col) == 0 or len(synthetic_col) == 0:
                continue
            
            # Compare distributions using Kolmogorov-Smirnov test
            try:
                ks_statistic, _ = stats.ks_2samp(real_col, synthetic_col)
                similarity = 1 - ks_statistic  # Convert to similarity (0-1)
                similarities.append(similarity)
            except:
                # Fallback: compare means and stds
                real_mean = real_col.mean()
                real_std = real_col.std()
                synthetic_mean = synthetic_col.mean()
                synthetic_std = synthetic_col.std()
                
                if real_std > 0:
                    mean_sim = 1 - abs(real_mean - synthetic_mean) / (abs(real_mean) + real_std)
                    std_sim = 1 - abs(real_std - synthetic_std) / (real_std + 1e-8)
                    similarity = (mean_sim + std_sim) / 2
                    similarities.append(max(0, min(1, similarity)))
        
        if not similarities:
            return 0.0
        
        return float(np.mean(similarities))
    
    def calculate_downstream_accuracy(self, real_data: pd.DataFrame,
                                    synthetic_data: pd.DataFrame,
                                    target_column: str) -> float:
        """Calculate downstream ML task accuracy"""
        if target_column not in real_data.columns:
            raise ValueError(f"Target column '{target_column}' not found")
        
        # Prepare data
        X_real = real_data.drop(columns=[target_column])
        y_real = real_data[target_column]
        
        X_synthetic = synthetic_data.drop(columns=[target_column]) if target_column in synthetic_data.columns else synthetic_data
        y_synthetic = synthetic_data[target_column] if target_column in synthetic_data.columns else None
        
        # Encode categorical columns in features
        from sklearn.preprocessing import LabelEncoder, OrdinalEncoder
        feature_encoders = {}
        
        # Encode categorical features in X_real
        for col in X_real.columns:
            if X_real[col].dtype == 'object' or X_real[col].dtype.name == 'category':
                encoder = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)
                X_real[col] = encoder.fit_transform(X_real[[col]]).ravel()
                feature_encoders[col] = encoder
        
        # Encode categorical features in X_synthetic (using same encoders)
        for col in X_synthetic.columns:
            if col in feature_encoders:
                X_synthetic[col] = feature_encoders[col].transform(X_synthetic[[col]]).ravel()
            elif X_synthetic[col].dtype == 'object' or X_synthetic[col].dtype.name == 'category':
                # If column exists in synthetic but not in real, encode it
                encoder = OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1)
                X_synthetic[col] = encoder.fit_transform(X_synthetic[[col]]).ravel()
        
        # Convert to numeric (handle any remaining non-numeric)
        X_real = X_real.select_dtypes(include=[np.number])
        X_synthetic = X_synthetic.select_dtypes(include=[np.number])
        
        # Ensure same columns
        common_cols = list(set(X_real.columns) & set(X_synthetic.columns))
        if len(common_cols) == 0:
            return 0.0
        
        X_real = X_real[common_cols]
        X_synthetic = X_synthetic[common_cols]
        
        # Encode labels
        le = LabelEncoder()
        y_real_encoded = le.fit_transform(y_real)
        
        if y_synthetic is not None:
            y_synthetic_encoded = le.transform(y_synthetic)
        else:
            # If synthetic data doesn't have labels, train on synthetic and test on real
            # Split real data
            X_real_train, X_real_test, y_real_train, y_real_test = train_test_split(
                X_real.values, y_real_encoded, test_size=0.3, random_state=42
            )
            
            # Train on synthetic
            model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=1)
            model.fit(X_synthetic.values[:len(X_real_train)], y_real_encoded[:len(X_real_train)])
            
            # Test on real
            y_pred = model.predict(X_real_test)
            accuracy = accuracy_score(y_real_test, y_pred)
            return float(accuracy)
        
        # Train on synthetic, test on real
        X_real_train, X_real_test, y_real_train, y_real_test = train_test_split(
            X_real.values, y_real_encoded, test_size=0.3, random_state=42
        )
        
        model = RandomForestClassifier(n_estimators=100, random_state=42, n_jobs=1)
        model.fit(X_synthetic.values, y_synthetic_encoded)
        
        y_pred = model.predict(X_real_test)
        accuracy = accuracy_score(y_real_test, y_pred)
        
        return float(accuracy)



