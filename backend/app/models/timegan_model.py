import torch
import torch.nn as nn
import numpy as np
import pandas as pd
from typing import Dict, Any, Optional, Tuple
from sklearn.preprocessing import MinMaxScaler
import os

class TimeGANGenerator(nn.Module):
    """Generator network for TimeGAN"""
    
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int):
        super(TimeGANGenerator, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        self.rnn = nn.GRU(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, input_dim)
        self.tanh = nn.Tanh()
    
    def forward(self, z: torch.Tensor) -> torch.Tensor:
        output, _ = self.rnn(z)
        output = self.fc(output)
        return self.tanh(output)

class TimeGANDiscriminator(nn.Module):
    """Discriminator network for TimeGAN"""
    
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int):
        super(TimeGANDiscriminator, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        self.rnn = nn.GRU(input_dim, hidden_dim, num_layers, batch_first=True)
        self.fc = nn.Linear(hidden_dim, 1)
        self.sigmoid = nn.Sigmoid()
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        output, _ = self.rnn(x)
        output = self.fc(output)
        return self.sigmoid(output)

class TimeGANEmbedder(nn.Module):
    """Embedder network for TimeGAN"""
    
    def __init__(self, input_dim: int, hidden_dim: int, num_layers: int):
        super(TimeGANEmbedder, self).__init__()
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        self.rnn = nn.GRU(input_dim, hidden_dim, num_layers, batch_first=True)
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        output, _ = self.rnn(x)
        return output

class TimeGANRecovery(nn.Module):
    """Recovery network for TimeGAN"""
    
    def __init__(self, hidden_dim: int, input_dim: int, num_layers: int):
        super(TimeGANRecovery, self).__init__()
        self.hidden_dim = hidden_dim
        self.input_dim = input_dim
        self.num_layers = num_layers
        
        self.rnn = nn.GRU(hidden_dim, input_dim, num_layers, batch_first=True)
    
    def forward(self, h: torch.Tensor) -> torch.Tensor:
        output, _ = self.rnn(h)
        return output

class TimeGANSupervisor(nn.Module):
    """Supervisor network for TimeGAN"""
    
    def __init__(self, hidden_dim: int, num_layers: int):
        super(TimeGANSupervisor, self).__init__()
        self.hidden_dim = hidden_dim
        self.num_layers = num_layers
        
        self.rnn = nn.GRU(hidden_dim, hidden_dim, num_layers, batch_first=True)
    
    def forward(self, h: torch.Tensor) -> torch.Tensor:
        output, _ = self.rnn(h)
        return output

class TimeGANModel:
    """Simple self-contained TimeGAN implementation for time-series generation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "epochs": 200,
            "batch_size": 128,
            "hidden_dim": 24,
            "num_layers": 3,
            "learning_rate": 0.001,
        }
        self.device = torch.device("cpu")
        self.scaler = MinMaxScaler()
        self.input_dim = None
        self.models = {}
        self.optimizers = {}
    
    def _prepare_data(self, data: pd.DataFrame) -> torch.Tensor:
        """Prepare time-series data for training"""
        # Normalize data
        scaled_data = self.scaler.fit_transform(data.values)
        
        # Convert to sequences (sliding window)
        seq_len = min(24, max(1, len(scaled_data) // 2))  # Use 24 or half the data length, at least 1
        sequences = []
        
        if len(scaled_data) >= seq_len:
            for i in range(len(scaled_data) - seq_len + 1):
                sequences.append(scaled_data[i:i+seq_len])
        
        if len(sequences) == 0:
            # If data is too short, use the whole dataset as a single sequence
            sequences = [scaled_data]
        
        sequences = np.array(sequences)
        return torch.FloatTensor(sequences)
    
    def train(self, data: pd.DataFrame, metadata: Optional[Dict] = None):
        """Train TimeGAN model"""
        self.input_dim = data.shape[1]
        hidden_dim = self.config["hidden_dim"]
        num_layers = self.config["num_layers"]
        lr = self.config["learning_rate"]
        epochs = self.config["epochs"]
        batch_size = self.config["batch_size"]
        
        # Prepare data
        real_data = self._prepare_data(data)
        
        # Initialize models
        self.models["embedder"] = TimeGANEmbedder(self.input_dim, hidden_dim, num_layers).to(self.device)
        self.models["recovery"] = TimeGANRecovery(hidden_dim, self.input_dim, num_layers).to(self.device)
        self.models["generator"] = TimeGANGenerator(self.input_dim, hidden_dim, num_layers).to(self.device)
        self.models["supervisor"] = TimeGANSupervisor(hidden_dim, num_layers).to(self.device)
        self.models["discriminator"] = TimeGANDiscriminator(self.input_dim, hidden_dim, num_layers).to(self.device)
        
        # Initialize optimizers
        for name, model in self.models.items():
            self.optimizers[name] = torch.optim.Adam(model.parameters(), lr=lr)
        
        # Training loop
        real_data = real_data.to(self.device)
        n_samples = len(real_data)
        
        for epoch in range(epochs):
            # Shuffle data
            indices = torch.randperm(n_samples)
            real_data_shuffled = real_data[indices]
            
            total_loss = 0
            
            for i in range(0, n_samples, batch_size):
                batch = real_data_shuffled[i:i+batch_size]
                batch_size_actual = batch.size(0)
                
                # Train embedder and recovery
                h = self.models["embedder"](batch)
                x_tilde = self.models["recovery"](h)
                e_loss = nn.MSELoss()(x_tilde, batch)
                
                self.optimizers["embedder"].zero_grad()
                self.optimizers["recovery"].zero_grad()
                e_loss.backward()
                self.optimizers["embedder"].step()
                self.optimizers["recovery"].step()
                
                # Train generator
                z = torch.randn(batch_size_actual, batch.size(1), self.input_dim).to(self.device)
                x_hat = self.models["generator"](z)
                h_hat = self.models["embedder"](x_hat)
                h_hat_supervise = self.models["supervisor"](h_hat)
                
                # Generator loss
                y_fake = self.models["discriminator"](x_hat)
                g_loss = -torch.mean(torch.log(y_fake + 1e-8))
                
                # Supervisor loss
                s_loss = nn.MSELoss()(h_hat_supervise, h_hat[:, 1:, :])
                
                g_total_loss = g_loss + 0.1 * s_loss
                
                self.optimizers["generator"].zero_grad()
                self.optimizers["supervisor"].zero_grad()
                g_total_loss.backward()
                self.optimizers["generator"].step()
                self.optimizers["supervisor"].step()
                
                # Train discriminator
                y_real = self.models["discriminator"](batch)
                y_fake_detached = self.models["discriminator"](x_hat.detach())
                
                d_loss = -torch.mean(torch.log(y_real + 1e-8) + torch.log(1 - y_fake_detached + 1e-8))
                
                self.optimizers["discriminator"].zero_grad()
                d_loss.backward()
                self.optimizers["discriminator"].step()
                
                total_loss += (e_loss + g_total_loss + d_loss).item()
            
            if (epoch + 1) % 50 == 0:
                avg_loss = total_loss / (n_samples // batch_size + 1)
                print(f"Epoch {epoch+1}/{epochs}, Loss: {avg_loss:.4f}")
        
        return self
    
    def generate(self, num_samples: int, seq_len: Optional[int] = None) -> pd.DataFrame:
        """Generate synthetic time-series data"""
        if self.models.get("generator") is None:
            raise ValueError("Model not trained. Call train() first.")
        
        if seq_len is None:
            seq_len = 24  # Default sequence length
        
        self.models["generator"].eval()
        with torch.no_grad():
            z = torch.randn(num_samples, seq_len, self.input_dim).to(self.device)
            synthetic_sequences = self.models["generator"](z)
            synthetic_data = synthetic_sequences.cpu().numpy()
        
        # Reshape to 2D
        synthetic_data = synthetic_data.reshape(-1, self.input_dim)
        
        # Inverse transform
        synthetic_data = self.scaler.inverse_transform(synthetic_data)
        
        # Create DataFrame
        columns = [f"feature_{i}" for i in range(self.input_dim)]
        synthetic_df = pd.DataFrame(synthetic_data, columns=columns)
        
        return synthetic_df

