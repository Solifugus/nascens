#!/usr/bin/env python3
"""Test batch generation with small scale"""
import asyncio
from config.archetypes import get_archetype
from config.paradigm import TrainingParadigm
from src.data_generation.stage1_generator import Stage1Generator

async def test():
    print("Testing batch generation (15 conversations, 5 stories)...")
    identity = get_archetype('neutral')
    paradigm = TrainingParadigm()
    gen = Stage1Generator(identity, paradigm=paradigm)
    await gen.generate_dataset(num_conversations=15, num_stories=5, batch_size=5)
    print(f'\n✓ Generated {len(gen.examples)} examples')
    return len(gen.examples)

if __name__ == "__main__":
    asyncio.run(test())
