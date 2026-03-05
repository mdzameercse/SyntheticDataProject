import os
from typing import Dict, Any

# Model configurations
MODEL_CONFIG: Dict[str, Any] = {
    "ctgan": {
        "epochs": 300,
        "batch_size": 500,
        "generator_lr": 2e-4,
        "discriminator_lr": 2e-4,
        "generator_decay": 1e-6,
        "discriminator_decay": 1e-6,
    },
    "timegan": {
        "epochs": 200,
        "batch_size": 128,
        "hidden_dim": 24,
        "num_layers": 3,
        "learning_rate": 0.001,
    },
    "gpt2_lora": {
        "epochs": 3,
        "batch_size": 4,
        "learning_rate": 5e-4,
        "lora_r": 8,
        "lora_alpha": 16,
        "max_length": 512,
    },
    "dcgan": {
        "epochs": 50,
        "batch_size": 64,
        "learning_rate": 0.0002,
        "beta1": 0.5,
        "nz": 100,  # latent vector size
        "ngf": 64,  # generator features
        "ndf": 64,  # discriminator features
    }
}

# Privacy configurations
PRIVACY_CONFIG: Dict[str, Any] = {
    "epsilon_values": [0.5, 1, 2, 5, 10],
    "delta": 1e-5,
    "max_grad_norm": 1.0,
    "noise_multiplier": 1.1,
}

# AutoML configurations
AUTOML_CONFIG: Dict[str, Any] = {
    "time_budget": 300,  # seconds
    "metric": "accuracy",
    "task": "classification",
}






