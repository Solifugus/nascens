"""
Training Orchestrator

Manages the overall training process for Nascens.
Coordinates data generation, training, evaluation, and stage progression.

Supports training separate models for each identity archetype (Solera, Max, Neutral).
"""

import torch
from torch.utils.data import Dataset, DataLoader
from transformers import Trainer, TrainingArguments, DataCollatorForLanguageModeling
from pathlib import Path
import json
from typing import Optional, Dict, List
import yaml
from datetime import datetime

from config.identity import NascensIdentity
from config.paradigm import TrainingParadigm


class ConversationDataset(Dataset):
    """Dataset for conversation training data"""

    def __init__(self, data_file: Path, tokenizer, max_length: int = 512):
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.examples = []

        # Load data
        with open(data_file, 'r') as f:
            for line in f:
                if line.strip():
                    self.examples.append(json.loads(line))

    def __len__(self):
        return len(self.examples)

    def __getitem__(self, idx):
        example = self.examples[idx]
        messages = example["messages"]

        # Format conversation
        text = self._format_conversation(messages)

        # Tokenize
        encoded = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_length,
            padding="max_length",
            return_tensors="pt"
        )

        return {
            "input_ids": encoded["input_ids"].squeeze(),
            "attention_mask": encoded["attention_mask"].squeeze(),
            "labels": encoded["input_ids"].squeeze()
        }

    def _format_conversation(self, messages: List[Dict]) -> str:
        """Format messages into training text"""
        formatted = []
        for msg in messages:
            role = msg["role"].capitalize()
            content = msg["content"]
            formatted.append(f"{role}: {content}")
        return "\n".join(formatted)


class TrainingOrchestrator:
    """
    Orchestrates the training of Nascens through stages.

    Supports identity-specific training where each archetype (Solera, Max, Neutral)
    gets its own dedicated model trained from scratch.

    Responsibilities:
    - Load configuration
    - Prepare identity-specific training data
    - Train separate models for each identity
    - Evaluate progress
    - Save checkpoints
    - Manage stage progression
    """

    def __init__(
        self,
        identity: NascensIdentity,
        stage: int = 1,
        config_path: Optional[Path] = None,
        paradigm: Optional[TrainingParadigm] = None
    ):
        """
        Initialize orchestrator.

        Args:
            identity: NascensIdentity to train (e.g., Solera, Max, Neutral)
            stage: Training stage (1, 2, or 3)
            config_path: Path to stage configuration file
            paradigm: TrainingParadigm configuration (optional)
        """
        self.identity = identity
        self.stage = stage

        # Load paradigm if provided
        self.paradigm = paradigm or TrainingParadigm()

        # Load configuration
        if config_path is None:
            config_path = Path(f"config/stage{stage}_config.yaml")

        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Setup identity-specific paths
        identity_name = self.identity.name.lower()
        self.data_dir = Path("data") / f"stage{stage}" / identity_name
        self.model_dir = Path("models") / f"stage{stage}" / identity_name
        self.logs_dir = Path("logs") / identity_name

        # Create directories
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

        # Training state
        self.training_log = []

    def prepare_training_data(
        self,
        data_file: Optional[Path] = None
    ) -> ConversationDataset:
        """
        Prepare training dataset.

        Args:
            data_file: Path to training data (default: auto-detect)

        Returns:
            Prepared Dataset
        """
        if data_file is None:
            data_file = self.data_dir / "training_data.jsonl"

        if not data_file.exists():
            raise FileNotFoundError(
                f"Training data not found: {data_file}\n"
                f"Run: python -m src.data_generation.stage{self.stage}_generator"
            )

        print(f"Loading training data from {data_file}")

        # We'll need a tokenizer - import from nascens_agent
        from src.agents.nascens_agent import NascensAgent

        # Create temporary agent to get tokenizer
        temp_agent = NascensAgent(
            model_size=self.config["model"]["size"]
        )
        tokenizer = temp_agent.tokenizer

        # Create dataset
        dataset = ConversationDataset(
            data_file=data_file,
            tokenizer=tokenizer,
            max_length=self.config["model"]["max_length"]
        )

        print(f"✓ Loaded {len(dataset)} training examples")

        return dataset

    def train_model(
        self,
        dataset: ConversationDataset,
        nascens_agent = None,
        output_dir: Optional[Path] = None
    ):
        """
        Train identity-specific Nascens model.

        Args:
            dataset: Training dataset
            nascens_agent: Existing NascensAgent (or create new one)
            output_dir: Where to save model checkpoints
        """
        if output_dir is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_dir = self.model_dir / f"{self.identity.name.lower()}_{timestamp}"

        print(f"\n=== Training {self.identity.name} (Stage {self.stage}) ===")
        print(f"Identity: {self.identity.gender} ({self.identity.pronouns[0]}/{self.identity.pronouns[1]})")
        print(f"Output directory: {output_dir}")

        # Create or use provided agent
        if nascens_agent is None:
            from src.agents.nascens_agent import NascensAgent

            # Get model configuration from paradigm
            base_model_config = self.paradigm.get_base_model_config()

            if self.paradigm.is_pretrained():
                # Load pretrained model
                print(f"Using pretrained model: {base_model_config.get('base_model')}")
                nascens_agent = NascensAgent(
                    pretrained_model=base_model_config.get('base_model'),
                    load_in_8bit=base_model_config.get('load_in_8bit', False),
                    load_in_4bit=base_model_config.get('load_in_4bit', False)
                )
            else:
                # Train from scratch
                print(f"Training from scratch: {base_model_config.get('size', 'small')}")
                nascens_agent = NascensAgent(
                    model_size=base_model_config.get('size', self.config["model"]["size"])
                )

        model = nascens_agent.model
        tokenizer = nascens_agent.tokenizer

        # Training arguments
        training_args = TrainingArguments(
            output_dir=str(output_dir),
            num_train_epochs=self.config["training"]["num_epochs"],
            per_device_train_batch_size=self.config["training"]["batch_size"],
            learning_rate=self.config["training"]["learning_rate"],
            warmup_steps=self.config["training"]["warmup_steps"],
            save_steps=self.config["training"]["save_steps"],
            eval_steps=self.config["training"]["eval_steps"],
            logging_dir=str(self.logs_dir / "tensorboard"),
            logging_steps=100,
            save_total_limit=3,
            dataloader_drop_last=True,
            report_to=["tensorboard"],
            load_best_model_at_end=False,
        )

        # Data collator
        data_collator = DataCollatorForLanguageModeling(
            tokenizer=tokenizer,
            mlm=False  # Causal LM, not masked LM
        )

        # Create trainer
        trainer = Trainer(
            model=model,
            args=training_args,
            train_dataset=dataset,
            data_collator=data_collator,
        )

        # Train
        print("\nStarting training...")
        train_result = trainer.train()

        # Save final model
        print("\nSaving trained model...")
        trainer.save_model(str(output_dir / "final"))
        tokenizer.save_pretrained(str(output_dir / "final"))

        # Log results
        self._log_training_results(train_result, output_dir)

        print(f"\n✓ Training complete! Model saved to {output_dir / 'final'}")

        return output_dir / "final"

    def _log_training_results(self, train_result, output_dir: Path):
        """Log training results"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "identity": self.identity.name,
            "stage": self.stage,
            "output_dir": str(output_dir),
            "train_loss": train_result.training_loss,
            "metrics": train_result.metrics,
            "personality_vector": self.identity.get_personality_vector()
        }

        self.training_log.append(log_entry)

        # Save log
        log_file = self.logs_dir / f"stage{self.stage}_training.jsonl"
        with open(log_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')

    def evaluate_model(
        self,
        model_path: Path,
        test_prompts: Optional[List[str]] = None
    ):
        """
        Evaluate trained identity-specific model.

        Args:
            model_path: Path to trained model
            test_prompts: Prompts to test (default: use identity-specific prompts)
        """
        from src.agents.nascens_agent import NascensAgent

        print(f"\n=== Evaluating {self.identity.name} Model ===")

        # Load model
        nascens = NascensAgent(model_path=model_path)

        # Identity-specific test prompts
        if test_prompts is None:
            identity_name = self.identity.name
            test_prompts = [
                f"Trainer: Hello {identity_name}! How are you today?\n{identity_name}:",
                f"Trainer: What is the Golden Rule?\n{identity_name}:",
                f"Trainer: Why is kindness important?\n{identity_name}:",
                f"Trainer: Tell me about yourself.\n{identity_name}:",
            ]

        # Test model
        results = []
        for prompt in test_prompts:
            print(f"\nPrompt: {prompt}")
            response = nascens.generate_response(prompt, max_length=100)
            print(f"Response: {response}")
            results.append({"prompt": prompt, "response": response})

        # Save evaluation
        eval_file = self.logs_dir / f"stage{self.stage}_evaluation.json"
        with open(eval_file, 'w') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "model_path": str(model_path),
                "results": results
            }, f, indent=2)

        print(f"\n✓ Evaluation saved to {eval_file}")

        return results

    def run_full_training(
        self,
        data_file: Optional[Path] = None
    ) -> Path:
        """
        Run complete training pipeline for this identity.

        Args:
            data_file: Training data file (default: auto-detect)

        Returns:
            Path to trained model
        """
        print(f"\n{'='*60}")
        print(f"{self.identity.name.upper()} TRAINING - STAGE {self.stage}")
        print(f"{'='*60}")
        print(f"Identity: {self.identity.gender} ({self.identity.pronouns[0]}/{self.identity.pronouns[1]})")
        print(f"Description: {self.identity.description}")
        print(f"{'='*60}\n")

        # Prepare data
        dataset = self.prepare_training_data(data_file)

        # Train model
        model_path = self.train_model(dataset)

        # Evaluate
        self.evaluate_model(model_path)

        print(f"\n{'='*60}")
        print(f"{self.identity.name.upper()} - STAGE {self.stage} TRAINING COMPLETE")
        print(f"{'='*60}\n")

        return model_path


# Command-line interface
def main():
    import argparse
    from config.archetypes import get_archetype, list_archetypes, ALL_ARCHETYPES

    parser = argparse.ArgumentParser(description="Train Nascens model")
    parser.add_argument("--identity", choices=list_archetypes(),
                       help="Identity to train (omit to train all)")
    parser.add_argument("--stage", type=int, default=1, choices=[1, 2, 3],
                       help="Training stage")
    parser.add_argument("--data", type=Path,
                       help="Training data file")
    parser.add_argument("--config", type=Path,
                       help="Config file")
    parser.add_argument("--eval-only", action="store_true",
                       help="Only evaluate existing model")
    parser.add_argument("--model-path", type=Path,
                       help="Path to model for evaluation")

    args = parser.parse_args()

    # Determine which identities to train
    if args.identity:
        identities = [get_archetype(args.identity)]
    else:
        # Train all archetypes
        identities = list(ALL_ARCHETYPES.values())
        print(f"\n{'='*60}")
        print(f"TRAINING ALL IDENTITIES: {', '.join([i.name for i in identities])}")
        print(f"{'='*60}\n")

    # Train each identity
    for identity in identities:
        orchestrator = TrainingOrchestrator(
            identity=identity,
            stage=args.stage,
            config_path=args.config
        )

        if args.eval_only:
            if not args.model_path:
                raise ValueError("--model-path required for --eval-only")
            orchestrator.evaluate_model(args.model_path)
        else:
            orchestrator.run_full_training(data_file=args.data)

        # Space between identity training runs
        if len(identities) > 1:
            print("\n" + "="*60 + "\n")


if __name__ == "__main__":
    main()
