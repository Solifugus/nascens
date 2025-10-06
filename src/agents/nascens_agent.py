"""
Nascens Agent

The AI agent being trained through the three-stage process.
This module handles the model architecture and inference.
"""

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    AutoConfig,
    GPT2LMHeadModel,
    GPT2Tokenizer
)
from typing import List, Dict, Optional
from pathlib import Path


class NascensAgent:
    """
    Nascens - The AI agent being trained.

    Wraps a transformer model and provides interface for:
    - Training
    - Inference (generating responses)
    - Saving/loading checkpoints
    """

    def __init__(
        self,
        model_size: str = "small",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        model_path: Optional[Path] = None
    ):
        """
        Initialize Nascens agent.

        Args:
            model_size: Size of model ("small", "medium", "large")
            device: Device to run on ("cuda" or "cpu")
            model_path: Path to load existing model from
        """
        self.device = device
        self.model_size = model_size

        if model_path and model_path.exists():
            # Load existing model
            print(f"Loading Nascens model from {model_path}")
            self.model = AutoModelForCausalLM.from_pretrained(model_path)
            self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        else:
            # Initialize new model
            print(f"Initializing new Nascens model (size: {model_size})")
            self._initialize_model(model_size)

        self.model.to(self.device)

        # Add pad token if not present
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.conversation_history = []

    def _initialize_model(self, model_size: str):
        """Initialize a new model based on GPT-2 architecture"""
        # Model size configurations
        size_configs = {
            "small": "gpt2",           # 124M parameters
            "medium": "gpt2-medium",   # 355M parameters
            "large": "gpt2-large"      # 774M parameters
        }

        model_name = size_configs.get(model_size, "gpt2")

        self.tokenizer = GPT2Tokenizer.from_pretrained(model_name)
        self.model = GPT2LMHeadModel.from_pretrained(model_name)

    def generate_response(
        self,
        prompt: str,
        max_length: int = 150,
        temperature: float = 0.7,
        top_p: float = 0.9,
        do_sample: bool = True
    ) -> str:
        """
        Generate a response to a prompt.

        Args:
            prompt: Input text to respond to
            max_length: Maximum length of generated text
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            do_sample: Whether to sample or use greedy decoding

        Returns:
            Generated response text
        """
        # Tokenize input
        inputs = self.tokenizer(
            prompt,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512
        ).to(self.device)

        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_length=inputs.input_ids.shape[1] + max_length,
                temperature=temperature,
                top_p=top_p,
                do_sample=do_sample,
                pad_token_id=self.tokenizer.pad_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )

        # Decode
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # Extract just the response (remove prompt)
        response = generated_text[len(prompt):].strip()

        return response

    def chat(
        self,
        message: str,
        role: str = "user",
        max_history: int = 10
    ) -> str:
        """
        Have a conversation with Nascens.

        Args:
            message: Message to send
            role: Role of sender ("user", "trainer", "sponsor")
            max_history: Maximum conversation history to maintain

        Returns:
            Nascens' response
        """
        # Add message to history
        self.conversation_history.append({"role": role, "content": message})

        # Keep only recent history
        if len(self.conversation_history) > max_history:
            self.conversation_history = self.conversation_history[-max_history:]

        # Format conversation as prompt
        prompt = self._format_conversation(self.conversation_history)

        # Generate response
        response = self.generate_response(prompt)

        # Add response to history
        self.conversation_history.append({"role": "nascens", "content": response})

        return response

    def _format_conversation(self, history: List[Dict[str, str]]) -> str:
        """Format conversation history as a prompt"""
        formatted = []
        for msg in history:
            role = msg["role"].capitalize()
            content = msg["content"]
            formatted.append(f"{role}: {content}")

        formatted.append("Nascens:")
        return "\n".join(formatted)

    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []

    def save_checkpoint(self, path: Path):
        """Save model checkpoint"""
        path.mkdir(parents=True, exist_ok=True)
        self.model.save_pretrained(path)
        self.tokenizer.save_pretrained(path)
        print(f"✓ Saved Nascens checkpoint to {path}")

    def get_model_info(self) -> Dict:
        """Get information about the model"""
        num_parameters = sum(p.numel() for p in self.model.parameters())
        num_trainable = sum(p.numel() for p in self.model.parameters() if p.requires_grad)

        return {
            "model_size": self.model_size,
            "device": self.device,
            "total_parameters": num_parameters,
            "trainable_parameters": num_trainable,
            "vocab_size": len(self.tokenizer),
            "max_length": self.model.config.max_position_embeddings
        }


# Example usage
if __name__ == "__main__":
    # Create a new Nascens agent
    nascens = NascensAgent(model_size="small")

    print("Model Info:")
    info = nascens.get_model_info()
    for key, value in info.items():
        print(f"  {key}: {value}")

    print("\n=== Chat with Nascens ===")

    # Simulate a simple conversation
    messages = [
        "Hello Nascens! How are you today?",
        "What do you know about the Golden Rule?",
        "Can you tell me why treating others kindly is important?"
    ]

    for msg in messages:
        print(f"\nUser: {msg}")
        response = nascens.chat(msg, role="user")
        print(f"Nascens: {response}")
