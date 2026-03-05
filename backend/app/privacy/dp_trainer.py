import torch
import torch.nn as nn
from opacus import PrivacyEngine
from opacus.validators import ModuleValidator
from typing import Dict, Any, Optional, Tuple
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score

class DPTrainer:
    """Differential Privacy trainer using Opacus"""
    
    def __init__(self, epsilon: float, delta: float = 1e-5, max_grad_norm: float = 1.0):
        self.epsilon = epsilon
        self.delta = delta
        self.max_grad_norm = max_grad_norm
        self.device = torch.device("cpu")
        self.privacy_engine = None
        self.model = None
    
    def _create_model(self, input_dim: int, num_classes: int = 2) -> nn.Module:
        """Create a simple neural network model"""
        model = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, num_classes)
        )
        return model
    
    def train_with_dp(self, X_train: np.ndarray, y_train: np.ndarray, 
                     epochs: int = 10, batch_size: int = 32) -> Tuple[nn.Module, Dict]:
        """Train model with differential privacy"""
        # Convert to tensors
        X_tensor = torch.FloatTensor(X_train)
        y_tensor = torch.LongTensor(y_train)
        
        # Create model
        num_classes = len(np.unique(y_train))
        self.model = self._create_model(X_train.shape[1], num_classes)
        
        # Validate model for DP
        self.model = ModuleValidator.fix(self.model)
        ModuleValidator.validate(self.model, strict=False)
        
        # Loss and optimizer
        criterion = nn.CrossEntropyLoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=0.001)
        
        # Create privacy engine
        self.privacy_engine = PrivacyEngine()
        
        self.model, optimizer, train_loader = self.privacy_engine.make_private(
            module=self.model,
            optimizer=optimizer,
            data_loader=torch.utils.data.DataLoader(
                torch.utils.data.TensorDataset(X_tensor, y_tensor),
                batch_size=batch_size,
                shuffle=True
            ),
            noise_multiplier=self._calculate_noise_multiplier(),
            max_grad_norm=self.max_grad_norm,
        )
        
        # Training loop
        self.model.train()
        for epoch in range(epochs):
            total_loss = 0
            for batch_X, batch_y in train_loader:
                optimizer.zero_grad()
                outputs = self.model(batch_X)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
        
        # Get privacy spent
        epsilon_spent = self.privacy_engine.get_epsilon(self.delta)
        
        return self.model, {
            "epsilon_spent": epsilon_spent,
            "delta": self.delta,
            "final_loss": total_loss / len(train_loader)
        }
    
    def _calculate_noise_multiplier(self) -> float:
        """Calculate noise multiplier based on epsilon"""
        # Simplified calculation - in practice, this would be more complex
        # For now, use a mapping based on epsilon
        if self.epsilon >= 10:
            return 0.5
        elif self.epsilon >= 5:
            return 0.8
        elif self.epsilon >= 2:
            return 1.1
        elif self.epsilon >= 1:
            return 1.5
        else:
            return 2.0
    
    def evaluate(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict[str, float]:
        """Evaluate model performance"""
        if self.model is None:
            raise ValueError("Model not trained")
        
        self.model.eval()
        X_tensor = torch.FloatTensor(X_test)
        y_tensor = torch.LongTensor(y_test)
        
        with torch.no_grad():
            outputs = self.model(X_tensor)
            _, predicted = torch.max(outputs, 1)
            accuracy = (predicted == y_tensor).float().mean().item()
        
        return {"accuracy": accuracy}






