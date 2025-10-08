#!/usr/bin/env python3
"""
Demo script to show archetype personality differences.

Displays the personality vectors and generates sample data for each archetype.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.archetypes import compare_archetypes, ALL_ARCHETYPES
from src.data_generation.vocabulary import get_linguistic_tendencies, format_tendencies_for_prompt
from src.data_generation.patterns import select_conversation_patterns, format_patterns_for_prompt


def main():
    print("\n" + "="*80)
    print("NASCENS ARCHETYPE DEMONSTRATION")
    print("="*80 + "\n")

    # Show archetype comparison
    compare_archetypes()

    # For each archetype, show linguistic tendencies and patterns
    print("\n" + "="*80)
    print("LINGUISTIC TENDENCIES & BEHAVIORAL PATTERNS")
    print("="*80 + "\n")

    for name, identity in ALL_ARCHETYPES.items():
        print(f"\n{identity.name.upper()}")
        print("-" * 60)

        # Get linguistic tendencies
        tendencies = get_linguistic_tendencies(
            identity.practical_vs_philosophical,
            identity.direct_vs_exploratory,
            identity.logical_vs_relational
        )

        print("\nLinguistic Tendencies:")
        print(f"  Question rate: {tendencies.question_rate:.2f}")
        print(f"  Why questions: {tendencies.why_questions:.2f}")
        print(f"  How questions: {tendencies.how_questions:.2f}")
        print(f"  Hedge words: {tendencies.hedge_words:.2f}")
        print(f"  Definite language: {tendencies.definite_language:.2f}")
        print(f"  Response length: {tendencies.response_length_preference:.2f}")

        # Get behavioral patterns
        patterns = select_conversation_patterns(identity)
        print(f"\nBehavioral Patterns ({len(patterns)} total):")
        for pattern in list(patterns)[:8]:  # Show first 8
            print(f"  • {pattern}")
        if len(patterns) > 8:
            print(f"  ... and {len(patterns) - 8} more")

        print()

    print("\n" + "="*80)
    print("SAMPLE GENERATION PROMPTS")
    print("="*80 + "\n")

    for name, identity in ALL_ARCHETYPES.items():
        print(f"\n{identity.name.upper()}")
        print("-" * 60)

        # Show what would be sent to OpenAI
        tendencies = get_linguistic_tendencies(
            identity.practical_vs_philosophical,
            identity.direct_vs_exploratory,
            identity.logical_vs_relational
        )
        patterns = select_conversation_patterns(identity)

        language_guidance = format_tendencies_for_prompt(tendencies)
        pattern_guidance = format_patterns_for_prompt(patterns)

        print("\nPrompt guidance for data generation:")
        print(language_guidance)
        print()
        print(pattern_guidance)
        print()

    print("\n" + "="*80)
    print("USAGE EXAMPLES")
    print("="*80 + "\n")

    print("Generate training data for a specific identity:")
    print("  python -m src.data_generation.stage1_generator --identity solera --conversations 10 --stories 5")
    print()
    print("Generate training data for all identities:")
    print("  python -m src.data_generation.stage1_generator --identity solera --conversations 100 --stories 10")
    print("  python -m src.data_generation.stage1_generator --identity max --conversations 100 --stories 10")
    print("  python -m src.data_generation.stage1_generator --identity neutral --conversations 100 --stories 10")
    print()
    print("Train a specific identity:")
    print("  python -m src.orchestrator.training_orchestrator --identity solera --stage 1")
    print()
    print("Train all identities:")
    print("  python -m src.orchestrator.training_orchestrator --stage 1")
    print()


if __name__ == "__main__":
    main()
