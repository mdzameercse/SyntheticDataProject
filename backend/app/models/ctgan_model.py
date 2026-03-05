import pandas as pd
import numpy as np
from ctgan.synthesizers.ctgan import CTGAN
from typing import Dict, Any, Optional
import os
import pickle

class CTGANModel:
    """CTGAN model for tabular synthetic data generation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        default_config = {
            "epochs": 300,
            "batch_size": 500,
            "generator_lr": 2e-4,
            "discriminator_lr": 2e-4,
            "generator_decay": 1e-6,
            "discriminator_decay": 1e-6,
        }
        if config:
            default_config.update(config)
        self.config = default_config
        self.model = None
        self.metadata = None
    
    def train(self, data: pd.DataFrame, metadata: Optional[Dict] = None):
        """Train CTGAN model on tabular data"""
        self.metadata = metadata
        
        # Detect discrete (categorical) columns
        # CTGAN needs to know which columns are categorical vs continuous
        discrete_columns = []
        for col in data.columns:
            # Check if column is object/string type or has low cardinality
            if data[col].dtype == 'object' or data[col].dtype.name == 'category':
                discrete_columns.append(col)
            elif data[col].dtype in ['int64', 'int32']:
                # Check if integer column has low cardinality (likely categorical)
                unique_ratio = data[col].nunique() / len(data[col])
                if unique_ratio < 0.05 or data[col].nunique() < 20:
                    discrete_columns.append(col)
        
        # Initialize model
        self.model = CTGAN(
            epochs=self.config["epochs"],
            batch_size=self.config["batch_size"],
            generator_lr=self.config["generator_lr"],
            discriminator_lr=self.config["discriminator_lr"],
            generator_decay=self.config["generator_decay"],
            discriminator_decay=self.config["discriminator_decay"],
            verbose=False
        )
        
        # Train model with discrete columns specified
        self.model.fit(data, discrete_columns=discrete_columns if discrete_columns else None)
        
        return self
    
    def generate(self, num_samples: int) -> pd.DataFrame:
        """Generate synthetic tabular data"""
        if self.model is None:
            raise ValueError("Model not trained. Call train() first.")
        
        synthetic_data = self.model.sample(num_samples)
        return synthetic_data
    
    def save(self, filepath: str):
        """Save trained model"""
        if self.model is None:
            raise ValueError("No model to save")
        
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "wb") as f:
            pickle.dump({"model": self.model, "metadata": self.metadata}, f)
    
    def load(self, filepath: str):
        """Load trained model"""
        with open(filepath, "rb") as f:
            data = pickle.load(f)
            self.model = data["model"]
            self.metadata = data.get("metadata")



