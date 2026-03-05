import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity, euclidean_distances
from typing import Dict, Any, Optional, Tuple
from scipy.spatial.distance import cdist

class PrivacyFilter:
    """Nearest-neighbor similarity filtering for privacy preservation"""
    
    def __init__(self, similarity_threshold: float = 0.95, metric: str = "cosine"):
        self.similarity_threshold = similarity_threshold
        self.metric = metric
        self.real_data = None
        self.numeric_cols = None
    
    def fit(self, real_data: pd.DataFrame):
        """Fit filter on real data"""
        # Convert categorical columns to numeric for similarity calculation
        real_data_processed = real_data.copy()
        for col in real_data_processed.columns:
            if real_data_processed[col].dtype == 'object' or real_data_processed[col].dtype.name == 'category':
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                real_data_processed[col] = le.fit_transform(real_data_processed[col].astype(str))
        
        # Select only numeric columns
        numeric_cols = real_data_processed.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) == 0:
            raise ValueError("No numeric columns available for privacy filter")
        
        self.numeric_cols = list(numeric_cols)
        self.real_data = real_data_processed[numeric_cols].values
        return self
    
    def filter(self, synthetic_data: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Filter synthetic data based on similarity to real data"""
        if self.real_data is None:
            raise ValueError("Filter not fitted. Call fit() first.")
        
        # Convert categorical columns to numeric for similarity calculation
        synthetic_data_processed = synthetic_data.copy()
        for col in synthetic_data_processed.columns:
            if synthetic_data_processed[col].dtype == 'object' or synthetic_data_processed[col].dtype.name == 'category':
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                synthetic_data_processed[col] = le.fit_transform(synthetic_data_processed[col].astype(str))
        
        # Select only numeric columns (matching those used in fit)
        if self.numeric_cols is None:
            numeric_cols = synthetic_data_processed.select_dtypes(include=[np.number]).columns
        else:
            # Use only columns that were present during fit
            available_cols = [col for col in self.numeric_cols if col in synthetic_data_processed.columns]
            if len(available_cols) == 0:
                raise ValueError("No matching numeric columns found between real and synthetic data")
            numeric_cols = available_cols
        
        synthetic_values = synthetic_data_processed[numeric_cols].values
        
        if self.metric == "cosine":
            # Calculate cosine similarity
            similarities = cosine_similarity(synthetic_values, self.real_data)
            max_similarities = np.max(similarities, axis=1)
        elif self.metric == "euclidean":
            # Calculate euclidean distances (inverse similarity)
            distances = cdist(synthetic_values, self.real_data, metric='euclidean')
            min_distances = np.min(distances, axis=1)
            # Normalize to similarity (0-1 range)
            max_dist = np.max(min_distances) if np.max(min_distances) > 0 else 1
            max_similarities = 1 - (min_distances / max_dist)
        else:
            raise ValueError(f"Unknown metric: {self.metric}")
        
        # Filter based on threshold
        mask = max_similarities < self.similarity_threshold
        
        filtered_data = synthetic_data[mask].reset_index(drop=True)
        
        stats = {
            "original_count": len(synthetic_data),
            "filtered_count": len(filtered_data),
            "removed_count": len(synthetic_data) - len(filtered_data),
            "removal_rate": (len(synthetic_data) - len(filtered_data)) / len(synthetic_data),
            "avg_similarity": float(np.mean(max_similarities)),
            "max_similarity": float(np.max(max_similarities)),
            "min_similarity": float(np.min(max_similarities))
        }
        
        return filtered_data, stats
    
    def calculate_privacy_score(self, synthetic_data: pd.DataFrame) -> float:
        """Calculate privacy score (lower similarity = higher privacy)"""
        if self.real_data is None:
            raise ValueError("Filter not fitted. Call fit() first.")
        
        # Convert categorical columns to numeric for similarity calculation
        synthetic_data_processed = synthetic_data.copy()
        for col in synthetic_data_processed.columns:
            if synthetic_data_processed[col].dtype == 'object' or synthetic_data_processed[col].dtype.name == 'category':
                from sklearn.preprocessing import LabelEncoder
                le = LabelEncoder()
                synthetic_data_processed[col] = le.fit_transform(synthetic_data_processed[col].astype(str))
        
        # Select only numeric columns (matching those used in fit)
        if self.numeric_cols is None:
            numeric_cols = synthetic_data_processed.select_dtypes(include=[np.number]).columns
        else:
            # Use only columns that were present during fit
            available_cols = [col for col in self.numeric_cols if col in synthetic_data_processed.columns]
            if len(available_cols) == 0:
                raise ValueError("No matching numeric columns found between real and synthetic data")
            numeric_cols = available_cols
        
        synthetic_values = synthetic_data_processed[numeric_cols].values
        
        if self.metric == "cosine":
            similarities = cosine_similarity(synthetic_values, self.real_data)
            max_similarities = np.max(similarities, axis=1)
        else:
            distances = cdist(synthetic_values, self.real_data, metric='euclidean')
            min_distances = np.min(distances, axis=1)
            max_dist = np.max(min_distances) if np.max(min_distances) > 0 else 1
            max_similarities = 1 - (min_distances / max_dist)
        
        # Privacy score: 1 - average similarity (higher is better)
        privacy_score = 1 - np.mean(max_similarities)
        return float(privacy_score)

