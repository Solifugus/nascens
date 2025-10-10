#!/usr/bin/env python3
"""
Test paradigm integration with data generators
"""

import asyncio
from pathlib import Path
from config.archetypes import get_archetype
from config.paradigm import TrainingParadigm
from src.data_generation.stage1_generator import Stage1Generator

async def test_stage1_paradigm():
    """Test Stage1Generator with paradigm"""

    print("="*70)
    print("  TESTING PARADIGM INTEGRATION")
    print("="*70)
    print()

    # Load paradigm
    paradigm = TrainingParadigm("config/paradigm.yaml")
    print("📋 Loaded Paradigm:")
    print(paradigm.summary())
    print()

    # Get identity
    identity = get_archetype("neutral")
    print(f"👤 Identity: {identity.name}")
    print()

    # Create generator with paradigm
    print("🔧 Creating Stage1Generator with paradigm...")
    generator = Stage1Generator(
        identity=identity,
        config_path="config/stage1_config.yaml",
        paradigm=paradigm
    )

    # Test pronoun retrieval
    pronouns = paradigm.get_pronouns()
    print(f"✓ Pronouns from paradigm: {pronouns}")

    # Test self-awareness settings
    print(f"✓ Self-awareness mode: {paradigm.self_awareness_mode}")
    print(f"✓ Is honest AI: {paradigm.is_honest_ai()}")
    print(f"✓ Perspective mode: {paradigm.perspective_mode}")
    print(f"✓ Is first person: {paradigm.is_first_person()}")

    # Test data scale
    conv_count = paradigm.get_stage1_conversation_count()
    story_count = paradigm.get_stage1_story_count()
    print(f"✓ Stage 1 conversations: {conv_count}")
    print(f"✓ Stage 1 stories: {story_count}")

    print()
    print("="*70)
    print("  ✅ PARADIGM INTEGRATION TEST PASSED")
    print("="*70)

if __name__ == "__main__":
    asyncio.run(test_stage1_paradigm())
