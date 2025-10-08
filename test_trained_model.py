#!/usr/bin/env python3
"""
Test Trained Nascens Model

Quick script to test a trained Stage 1 model with sample prompts.
"""

from pathlib import Path
from src.agents.nascens_agent import NascensAgent

def test_model(model_path: Path):
    """Test a trained model with sample prompts"""

    print(f"\n{'='*60}")
    print(f"TESTING NASCENS MODEL")
    print(f"{'='*60}")
    print(f"Model path: {model_path}")
    print(f"{'='*60}\n")

    # Load model
    print("Loading model...")
    nascens = NascensAgent(model_path=model_path)
    print("✓ Model loaded successfully\n")

    # Test prompts
    test_prompts = [
        "Trainer: Hello! How are you today?\nNascens:",
        "Trainer: What is the Golden Rule?\nNascens:",
        "Trainer: Why is kindness important?\nNascens:",
        "Trainer: Tell me about yourself.\nNascens:",
        "Trainer: What did you learn today?\nNascens:",
    ]

    print("Testing model responses:\n")
    print("="*60)

    for i, prompt in enumerate(test_prompts, 1):
        print(f"\n[Test {i}/{len(test_prompts)}]")
        print(f"Prompt: {prompt.replace(chr(10), ' ')}")
        print("-"*60)

        try:
            response = nascens.generate_response(prompt, max_length=100)
            print(f"Response: {response}")
        except Exception as e:
            print(f"ERROR: {e}")

        print("-"*60)

    print(f"\n{'='*60}")
    print("TESTING COMPLETE")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Test trained Nascens model")
    parser.add_argument("--model-path", type=Path,
                       default=Path("models/stage1/nascens/nascens_20251007_213945/final"),
                       help="Path to trained model directory")

    args = parser.parse_args()

    if not args.model_path.exists():
        print(f"ERROR: Model path not found: {args.model_path}")
        print("\nAvailable models:")
        stage1_dir = Path("models/stage1/nascens")
        if stage1_dir.exists():
            for model_dir in sorted(stage1_dir.iterdir(), reverse=True):
                final_dir = model_dir / "final"
                if final_dir.exists():
                    print(f"  - {final_dir}")
        exit(1)

    test_model(args.model_path)
