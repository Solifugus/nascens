#!/usr/bin/env python3
"""
Complete Stage 2 training pipeline:
1. Generate curriculum data
2. Train Stage 2 model using Stage 1 as base
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.data_generation.stage2_generator import Stage2Generator
from src.orchestrator.training_orchestrator import TrainingOrchestrator
from config.archetypes import get_archetype


async def main():
    print("=" * 70)
    print("  STAGE 2 COMPLETE TRAINING PIPELINE")
    print("=" * 70)
    print()

    # Get identity
    identity = get_archetype("neutral")
    print(f"Training identity: {identity.name}")
    print()

    # =========================================================================
    # STEP 1: Generate Stage 2 Training Data
    # =========================================================================
    print("─" * 70)
    print("  STEP 1: Generate Stage 2 Curriculum Data")
    print("─" * 70)
    print()

    generator = Stage2Generator(
        identity=identity,
        config_path=Path("config/stage2_config.yaml")
    )

    # Generate with minimal lessons for PoC (use 1 lesson per subtopic)
    await generator.generate_dataset(lessons_per_subtopic=1)

    # Export
    data_file = generator.export_for_training()

    # Show statistics
    stats = generator.get_statistics()
    print("\n📊 Dataset Statistics:")
    for key, value in stats.items():
        print(f"   {key}: {value}")

    print(f"\n✓ Step 1 Complete: Training data ready at {data_file}")
    print()

    # =========================================================================
    # STEP 2: Train Stage 2 Model
    # =========================================================================
    print("─" * 70)
    print("  STEP 2: Train Stage 2 Model")
    print("─" * 70)
    print()

    # Create orchestrator
    orchestrator = TrainingOrchestrator(
        identity=identity,
        stage=2,
        config_path=Path("config/stage2_config.yaml")
    )

    # Find Stage 1 model
    stage1_models = list(Path("models/stage1/nascens").glob("nascens_*/final"))
    if not stage1_models:
        print("✗ No Stage 1 model found!")
        print("  Please train Stage 1 first.")
        return 1

    # Use most recent Stage 1 model
    base_model = max(stage1_models, key=lambda p: p.stat().st_mtime)
    print(f"Using Stage 1 base model: {base_model}")
    print()

    # Update config to use this base model
    orchestrator.config["model"]["base_model_path"] = str(base_model)

    # Load training data
    print(f"Loading training data from: {data_file}")
    dataset = orchestrator.prepare_training_data(data_file)
    print(f"✓ Loaded {len(dataset)} training examples")
    print()

    # Train model
    print("Training Stage 2 model...")
    print("(This will take several minutes)")
    print()

    model_path = orchestrator.train_model(dataset)

    print()
    print("=" * 70)
    print("✓ STAGE 2 TRAINING COMPLETE!")
    print(f"  Model saved to: {model_path}")
    print("=" * 70)
    print()
    print("Next steps:")
    print("  - Test the model with test prompts")
    print("  - Stage 3: Independent Research (future)")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
