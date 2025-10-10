"""
Unified Training Pipeline

Single tool to execute the complete Nascens training process step-by-step.
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional
import yaml

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.data_generation.stage1_generator import Stage1Generator
from src.orchestrator.training_orchestrator import TrainingOrchestrator
from src.agents.nascens_agent import NascensAgent
from config.archetypes import get_archetype
from config.paradigm import TrainingParadigm


class TrainingPipeline:
    """
    Unified pipeline for complete Nascens training.

    Steps:
    1. Generate training data (conversations + stories + texts)
    2. Train model
    3. Evaluate model
    4. Save final model
    """

    def __init__(
        self,
        stage: int = 1,
        config_path: Optional[Path] = None,
        identity: str = "neutral",
        paradigm_path: Optional[Path] = None
    ):
        self.stage = stage
        self.config_path = config_path or Path(f"config/stage{stage}_config.yaml")
        self.identity = get_archetype(identity)

        # Load paradigm configuration
        self.paradigm = TrainingParadigm(str(paradigm_path) if paradigm_path else "config/paradigm.yaml")

        # Load config
        with open(self.config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Paths
        self.data_dir = Path("data") / f"stage{stage}"
        self.model_dir = Path("models") / f"stage{stage}"
        self.logs_dir = Path("logs")

        # Create directories
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def print_header(self, text: str):
        """Print a nice header"""
        print(f"\n{'='*70}")
        print(f"  {text}")
        print(f"{'='*70}\n")

    def print_step(self, step_num: int, step_name: str):
        """Print step header"""
        print(f"\n{'─'*70}")
        print(f"  STEP {step_num}: {step_name}")
        print(f"{'─'*70}\n")

    async def step1_generate_data(
        self,
        num_conversations: Optional[int] = None,
        num_stories: Optional[int] = None,
        include_texts: bool = True
    ) -> Path:
        """
        Step 1: Generate training data

        Args:
            num_conversations: Number of conversations to generate
            num_stories: Number of stories to generate
            include_texts: Whether to include text library

        Returns:
            Path to generated training data
        """
        self.print_step(1, "Generate Training Data")

        # Initialize generator with identity and paradigm
        generator = Stage1Generator(
            identity=self.identity,
            config_path=str(self.config_path),
            paradigm=self.paradigm
        )

        # Generate conversations and stories
        await generator.generate_dataset(
            num_conversations=num_conversations,
            num_stories=num_stories
        )

        # Include text library if requested
        if include_texts:
            print("\nIncluding texts from library...")
            from src.data_generation.text_library import TextLibrary

            text_lib = TextLibrary()

            # Process texts asynchronously
            text_examples = await text_lib.process_all_texts()

            if text_examples:
                generator.examples.extend(text_examples)
                print(f"✓ Added {len(text_examples)} text-based training examples")
            else:
                print("  (No texts in library yet)")

        # Export
        output_file = generator.export_for_training()

        # Show statistics
        stats = generator.get_statistics()
        print("\n📊 Dataset Statistics:")
        for key, value in stats.items():
            print(f"   {key}: {value}")

        print(f"\n✓ Step 1 Complete: Training data ready at {output_file}")

        return output_file

    def step2_train_model(
        self,
        data_file: Path,
        model_size: Optional[str] = None
    ) -> Path:
        """
        Step 2: Train the model

        Args:
            data_file: Path to training data
            model_size: Model size override

        Returns:
            Path to trained model
        """
        self.print_step(2, "Train Nascens Model")

        # Create orchestrator with paradigm
        orchestrator = TrainingOrchestrator(
            identity=self.identity,
            stage=self.stage,
            config_path=self.config_path,
            paradigm=self.paradigm
        )

        # Override model size if provided
        if model_size:
            orchestrator.config["model"]["size"] = model_size

        # Prepare data
        print("Loading training data...")
        dataset = orchestrator.prepare_training_data(data_file)

        # Train
        print(f"\nTraining model (size: {orchestrator.config['model']['size']})...")
        print("This may take a while...\n")

        model_path = orchestrator.train_model(dataset)

        print(f"\n✓ Step 2 Complete: Model trained and saved to {model_path}")

        return model_path

    def step3_evaluate_model(self, model_path: Path):
        """
        Step 3: Evaluate the trained model

        Args:
            model_path: Path to trained model
        """
        self.print_step(3, "Evaluate Trained Model")

        orchestrator = TrainingOrchestrator(
            identity=self.identity,
            stage=self.stage,
            config_path=self.config_path,
            paradigm=self.paradigm
        )

        # Test prompts
        test_prompts = [
            "Trainer: Hello Nascens! How are you today?\nNascens:",
            "Trainer: What is the Golden Rule?\nNascens:",
            "Trainer: Why is kindness important?\nNascens:",
            "Trainer: Tell me about yourself.\nNascens:",
            "Sponsor: What have you learned so far?\nNascens:",
        ]

        print("Testing model responses...\n")
        results = orchestrator.evaluate_model(model_path, test_prompts)

        print(f"\n✓ Step 3 Complete: Evaluation saved")

    def step4_finalize(self, model_path: Path):
        """
        Step 4: Finalize and provide next steps

        Args:
            model_path: Path to trained model
        """
        self.print_step(4, "Finalization")

        print("Training pipeline complete! 🎉\n")
        print("📁 Your trained model is at:")
        print(f"   {model_path}\n")

        print("🚀 Next steps:")
        print(f"   1. Chat with Nascens:")
        print(f"      python -m src.sponsor_interface.cli --model {model_path}")
        print()
        print(f"   2. Run more training with different data")
        print(f"   3. Move to Stage 2 (self-awareness training)")
        print()

    async def run_full_pipeline(
        self,
        num_conversations: Optional[int] = None,
        num_stories: Optional[int] = None,
        model_size: Optional[str] = None,
        include_texts: bool = True,
        skip_training: bool = False
    ):
        """
        Run the complete training pipeline

        Args:
            num_conversations: Number of conversations to generate
            num_stories: Number of stories to generate
            model_size: Model size (small/medium/large)
            include_texts: Include text library
            skip_training: Skip training step (useful for testing data generation)
        """
        self.print_header(f"NASCENS TRAINING PIPELINE - STAGE {self.stage}")

        # Display paradigm configuration
        print("🔬 Research Paradigm Configuration:")
        print(self.paradigm.summary())
        print()

        start_time = datetime.now()

        # Step 1: Generate data
        data_file = await self.step1_generate_data(
            num_conversations=num_conversations,
            num_stories=num_stories,
            include_texts=include_texts
        )

        if skip_training:
            print("\n⚠️  Skipping training (--skip-training flag set)")
            print(f"✓ Training data ready at: {data_file}")
            return

        # Step 2: Train model
        model_path = self.step2_train_model(data_file, model_size)

        # Step 3: Evaluate
        self.step3_evaluate_model(model_path)

        # Step 4: Finalize
        self.step4_finalize(model_path)

        # Show timing
        duration = datetime.now() - start_time
        print(f"⏱️  Total time: {duration}")
        print()


async def main():
    """Command-line interface"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Nascens Training Pipeline - Complete training in one command"
    )

    # Pipeline configuration
    parser.add_argument("--stage", type=int, default=1, choices=[1, 2, 3],
                       help="Training stage (default: 1)")
    parser.add_argument("--config", type=Path,
                       help="Config file path")
    parser.add_argument("--identity", type=str, default="neutral",
                       choices=["neutral", "solera", "max"],
                       help="Identity archetype (default: neutral)")
    parser.add_argument("--paradigm", type=Path,
                       help="Paradigm config file path (default: config/paradigm.yaml)")

    # Data generation
    parser.add_argument("--conversations", type=int,
                       help="Number of conversations to generate")
    parser.add_argument("--stories", type=int,
                       help="Number of stories to generate")
    parser.add_argument("--no-texts", action="store_true",
                       help="Don't include text library")

    # Model configuration
    parser.add_argument("--model-size", choices=["small", "medium", "large"],
                       help="Model size (default: from config)")

    # Pipeline control
    parser.add_argument("--skip-training", action="store_true",
                       help="Skip training (generate data only)")

    # Presets
    parser.add_argument("--preset", choices=["quick", "dev", "production"],
                       help="Use preset configuration")

    args = parser.parse_args()

    # Apply presets
    if args.preset == "quick":
        # Quick test: 10 conversations, 3 stories, skip training
        args.conversations = args.conversations or 10
        args.stories = args.stories or 3
        args.skip_training = True
        print("📦 Using 'quick' preset: minimal data, no training")

    elif args.preset == "dev":
        # Development: 100 conversations, 20 stories, small model
        args.conversations = args.conversations or 100
        args.stories = args.stories or 20
        args.model_size = args.model_size or "small"
        print("🔧 Using 'dev' preset: moderate data, small model")

    elif args.preset == "production":
        # Production: 1000 conversations, 100 stories, medium model
        args.conversations = args.conversations or 1000
        args.stories = args.stories or 100
        args.model_size = args.model_size or "medium"
        print("🚀 Using 'production' preset: large data, medium model")

    # Create pipeline
    pipeline = TrainingPipeline(
        stage=args.stage,
        config_path=args.config,
        identity=args.identity,
        paradigm_path=args.paradigm
    )

    # Run pipeline
    await pipeline.run_full_pipeline(
        num_conversations=args.conversations,
        num_stories=args.stories,
        model_size=args.model_size,
        include_texts=not args.no_texts,
        skip_training=args.skip_training
    )


if __name__ == "__main__":
    asyncio.run(main())
