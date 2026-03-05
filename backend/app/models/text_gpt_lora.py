import torch
from transformers import GPT2LMHeadModel, GPT2Tokenizer, TrainingArguments, Trainer, DataCollatorForLanguageModeling
from peft import LoraConfig, get_peft_model, TaskType
from datasets import Dataset
from typing import Dict, Any, Optional, List
import os

class TextGPTLoRAModel:
    """GPT-2 with LoRA for text generation"""
    
    def __init__(self, config: Optional[Dict[str, Any]] = None):
        self.config = config or {
            "epochs": 3,
            "batch_size": 4,
            "learning_rate": 5e-4,
            "lora_r": 8,
            "lora_alpha": 16,
            "max_length": 512,
        }
        self.device = torch.device("cpu")
        self.model = None
        self.tokenizer = None
        self.base_model_name = "gpt2"
    
    def _prepare_dataset(self, texts: List[str]) -> Dataset:
        """Prepare text dataset for training"""
        def tokenize_function(examples):
            return self.tokenizer(
                examples["text"],
                truncation=True,
                max_length=self.config["max_length"],
                padding="max_length"
            )
        
        dataset = Dataset.from_dict({"text": texts})
        tokenized_dataset = dataset.map(tokenize_function, batched=True, remove_columns=["text"])
        return tokenized_dataset
    
    def train(self, data, metadata: Optional[Dict] = None):
        """Train GPT-2 with LoRA on text data"""
        # Extract text data
        if hasattr(data, "values"):
            # DataFrame
            if "text" in data.columns:
                texts = data["text"].dropna().tolist()
            else:
                texts = data.iloc[:, 0].dropna().astype(str).tolist()
        elif isinstance(data, list):
            texts = data
        else:
            raise ValueError("Data must be DataFrame or list of strings")
        
        if len(texts) == 0:
            raise ValueError("No text data found")
        
        # Initialize tokenizer and model
        self.tokenizer = GPT2Tokenizer.from_pretrained(self.base_model_name)
        self.tokenizer.pad_token = self.tokenizer.eos_token
        
        base_model = GPT2LMHeadModel.from_pretrained(self.base_model_name)
        
        # Configure LoRA
        lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=self.config["lora_r"],
            lora_alpha=self.config["lora_alpha"],
            lora_dropout=0.1,
            target_modules=["c_attn", "c_proj"]
        )
        
        # Apply LoRA
        self.model = get_peft_model(base_model, lora_config)
        self.model.print_trainable_parameters()
        
        # Prepare dataset
        dataset = self._prepare_dataset(texts)
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir="./text_model_output",
            num_train_epochs=self.config["epochs"],
            per_device_train_batch_size=self.config["batch_size"],
            learning_rate=self.config["learning_rate"],
            logging_steps=10,
            save_strategy="no",
            remove_unused_columns=False,
        )
        
        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False
        )
        
        # Trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            data_collator=data_collator,
        )
        
        # Train
        trainer.train()
        
        return self
    
    def generate(self, num_samples: int, prompt: Optional[str] = None, max_length: int = 100) -> List[str]:
        """Generate synthetic text data"""
        if self.model is None or self.tokenizer is None:
            raise ValueError("Model not trained. Call train() first.")
        
        self.model.eval()
        generated_texts = []
        
        if prompt is None:
            prompt = "The"
        
        for _ in range(num_samples):
            inputs = self.tokenizer.encode(prompt, return_tensors="pt")
            
            with torch.no_grad():
                outputs = self.model.generate(
                    inputs,
                    max_length=max_length,
                    num_return_sequences=1,
                    temperature=0.8,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id
                )
            
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            generated_texts.append(generated_text)
        
        return generated_texts
    
    def save(self, filepath: str):
        """Save trained model"""
        if self.model is None:
            raise ValueError("No model to save")
        
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else ".", exist_ok=True)
        self.model.save_pretrained(filepath)
        self.tokenizer.save_pretrained(filepath)
    
    def load(self, filepath: str):
        """Load trained model"""
        from peft import PeftModel
        
        self.tokenizer = GPT2Tokenizer.from_pretrained(filepath)
        base_model = GPT2LMHeadModel.from_pretrained(self.base_model_name)
        self.model = PeftModel.from_pretrained(base_model, filepath)






