"""
Interactive Experiment Comparison

Python script for comparing training experiments interactively.
Run this in a Jupyter notebook or as a standalone script.

Usage:
    python notebooks/experiment_comparison.py
"""

import sys
from pathlib import Path

# Add parent to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.analysis.experiment_comparison import ExperimentComparison


def example_comparison():
    """
    Example: Compare from-scratch vs Qwen3 experiments

    This is a template - update paths to your actual trained models.
    """
    print("="*70)
    print("NASCENS EXPERIMENT COMPARISON")
    print("="*70 + "\n")

    # Create comparison
    comparison = ExperimentComparison()

    # Example paths (update these to your actual model paths)
    from_scratch_path = Path("models/stage1/neutral/neutral_20250110_120000/final")
    qwen3_path = Path("models/stage1/neutral/neutral_20250110_140000/final")

    # Check if models exist
    if not from_scratch_path.exists():
        print("⚠ From-scratch model not found")
        print(f"  Expected: {from_scratch_path}")
        print("\nTo train from-scratch model:")
        print("  python -m src.orchestrator.pipeline --stage 1 --identity neutral \\")
        print("    --paradigm config/paradigm.yaml --conversations 100 --stories 20")
        print()

    if not qwen3_path.exists():
        print("⚠ Qwen3 model not found")
        print(f"  Expected: {qwen3_path}")
        print("\nTo train Qwen3 model:")
        print("  python -m src.orchestrator.pipeline --stage 1 --identity neutral \\")
        print("    --paradigm config/paradigm_qwen3.yaml --conversations 100 --stories 20")
        print()

    if not (from_scratch_path.exists() or qwen3_path.exists()):
        print("No models found. Please train models first.")
        return

    # Add experiments
    if from_scratch_path.exists():
        comparison.add_experiment(
            "from_scratch",
            from_scratch_path,
            paradigm_path=Path("config/paradigm.yaml")
        )

    if qwen3_path.exists():
        comparison.add_experiment(
            "qwen3",
            qwen3_path,
            paradigm_path=Path("config/paradigm_qwen3.yaml")
        )

    # Evaluate all
    print("\n" + "="*70)
    print("EVALUATING MODELS")
    print("="*70 + "\n")

    comparison.evaluate_all()

    # Generate report
    comparison.generate_report(output_file=Path("reports/experiment_comparison.md"))


def custom_comparison():
    """
    Custom comparison - add your own experiments here
    """
    comparison = ExperimentComparison()

    # Add your experiments
    # comparison.add_experiment("my_experiment", Path("path/to/model"))

    # Evaluate
    comparison.evaluate_all()

    # Generate report
    comparison.generate_report()


def quick_test():
    """
    Quick test: Load latest models from each paradigm directory
    """
    comparison = ExperimentComparison()

    # Find latest models
    stage1_dir = Path("models/stage1/neutral")

    if not stage1_dir.exists():
        print(f"⚠ No models found in {stage1_dir}")
        return

    # Get all model directories
    model_dirs = sorted(
        [d for d in stage1_dir.iterdir() if d.is_dir()],
        key=lambda x: x.stat().st_mtime,
        reverse=True
    )

    if not model_dirs:
        print(f"⚠ No trained models found in {stage1_dir}")
        return

    print(f"Found {len(model_dirs)} trained models:")
    for i, model_dir in enumerate(model_dirs[:5]):  # Show latest 5
        final_path = model_dir / "final"
        if final_path.exists():
            print(f"  {i+1}. {model_dir.name}")

    # Add latest 2 models for comparison
    for i, model_dir in enumerate(model_dirs[:2]):
        final_path = model_dir / "final"
        if final_path.exists():
            comparison.add_experiment(
                f"model_{i+1}",
                final_path
            )

    if len(comparison.experiments) < 2:
        print("\n⚠ Need at least 2 models for comparison")
        return

    # Evaluate and report
    comparison.evaluate_all()
    comparison.generate_report(output_file=Path("reports/quick_comparison.md"))


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Interactive experiment comparison")
    parser.add_argument("--mode", choices=["example", "custom", "quick"], default="example",
                       help="Comparison mode")

    args = parser.parse_args()

    if args.mode == "example":
        example_comparison()
    elif args.mode == "custom":
        custom_comparison()
    elif args.mode == "quick":
        quick_test()
