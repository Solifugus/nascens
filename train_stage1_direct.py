#!/usr/bin/env python3
"""
Direct Stage 1 training using existing data.
Bypasses data generation step.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.orchestrator.training_orchestrator import TrainingOrchestrator
from config.archetypes import get_archetype

def main():
    print("=" * 70)
    print("  STAGE 1 TRAINING - DIRECT (Using Existing Data)")
    print("=" * 70)
    print()

    # Get identity
    identity = get_archetype("neutral")
    print(f"Training identity: {identity.name}")

    # Create orchestrator
    print("Creating training orchestrator...")
    orchestrator = TrainingOrchestrator(
        identity=identity,
        stage=1,
        config_path=Path("config/stage1_config.yaml")
    )
    print(f"✓ Orchestrator created")
    print(f"  Model dir: {orchestrator.model_dir}")
    print()

    # Load existing training data
    data_file = Path("data/stage1/training_data.jsonl")
    if not data_file.exists():
        print(f"✗ Training data not found: {data_file}")
        return 1

    print(f"Loading training data from: {data_file}")
    dataset = orchestrator.prepare_training_data(data_file)
    print(f"✓ Loaded {len(dataset)} training examples")
    print()

    # Train model
    print("Training model...")
    print("(This will take several minutes)")
    print()

    model_path = orchestrator.train_model(dataset)

    print()
    print("=" * 70)
    print(f"✓ TRAINING COMPLETE!")
    print(f"  Model saved to: {model_path}")
    print("=" * 70)

    return 0

if __name__ == "__main__":
    sys.exit(main())
