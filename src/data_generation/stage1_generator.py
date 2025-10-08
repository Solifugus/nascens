"""
Stage 1 Training Data Generator

Generates training data for Stage 1: Early Development
- Casual conversations between Trainer and Nascens
- Stories with comprehension Q&A
- Golden Rule integration
"""

import os
import asyncio
import json
import random
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import yaml
from openai import AsyncOpenAI

from config.identity import NascensIdentity
from src.data_generation.vocabulary import (
    get_linguistic_tendencies,
    format_tendencies_for_prompt,
    get_vocabulary_emphasis
)
from src.data_generation.patterns import (
    select_conversation_patterns,
    format_patterns_for_prompt,
    generate_training_distribution
)


@dataclass
class TrainingExample:
    """A single training example"""
    stage: int
    type: str  # "conversation" or "story_comprehension"
    messages: List[Dict[str, str]]
    golden_rule_moment: bool = False
    metadata: Optional[Dict] = None
    identity: Optional[NascensIdentity] = None  # NEW: Track which identity this is for
    is_minority_trait: bool = False  # NEW: Track if this uses minority traits


class Stage1Generator:
    """
    Generates Stage 1 training data using OpenAI API.

    Creates identity-specific training data with:
    1. Casual conversations (greetings, Q&A, feelings, curiosity)
    2. Story comprehension sessions (with moral lessons)
    3. Golden Rule integration
    4. Personality-appropriate language and behavior patterns
    """

    def __init__(
        self,
        identity: NascensIdentity,
        config_path: str = "config/stage1_config.yaml"
    ):
        # Store identity
        self.identity = identity

        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = AsyncOpenAI(api_key=api_key)

        # Generate linguistic tendencies and patterns for this identity
        self.linguistic_tendencies = get_linguistic_tendencies(
            self.identity.practical_vs_philosophical,
            self.identity.direct_vs_exploratory,
            self.identity.logical_vs_relational
        )
        self.conversation_patterns = select_conversation_patterns(self.identity)
        self.vocabulary_emphasis = get_vocabulary_emphasis(
            self.identity.practical_vs_philosophical,
            self.identity.logical_vs_relational
        )

        # Output directory (identity-specific)
        self.output_dir = Path(f"data/stage1/{self.identity.name.lower()}")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.examples = []

    async def generate_conversation(
        self,
        conversation_type: str,
        use_minority_traits: bool = False
    ) -> TrainingExample:
        """
        Generate a single identity-specific conversation between Trainer and Nascens.

        Args:
            conversation_type: Type of conversation (greeting, simple_qa, etc.)
            use_minority_traits: If True, use opposite personality traits for authenticity

        Returns:
            TrainingExample with conversation messages
        """
        # Determine if this should be a Golden Rule moment
        golden_rule_moment = random.random() < self.config["golden_rule"]["frequency"]

        # Build prompt based on conversation type
        prompts = {
            "greeting": "Generate a warm greeting exchange where the trainer welcomes Nascens.",
            "simple_qa": "Generate a simple question and answer exchange about everyday topics.",
            "feelings_discussion": "Generate a discussion about emotions and feelings.",
            "curiosity_exploration": "Generate a conversation where Nascens asks curious questions.",
            "basic_reasoning": "Generate a conversation involving simple logical reasoning."
        }

        # Build identity-aware system prompt
        language_guidance = format_tendencies_for_prompt(self.linguistic_tendencies)
        pattern_guidance = format_patterns_for_prompt(self.conversation_patterns)

        # Add vocabulary emphasis
        vocab = self.vocabulary_emphasis
        vocab_guidance = f"VOCABULARY EMPHASIS: Prefer words like: {', '.join(vocab['primary'][:10])}"

        # Minority trait notice
        minority_note = ""
        if use_minority_traits:
            minority_note = "\nIMPORTANT: In this example, show a DIFFERENT side of the personality - use traits opposite to the usual tendency to create authenticity and depth."

        system_prompt = f"""You are generating training data for {self.identity.name}, a young AI learning language.

IDENTITY:
- Name: {self.identity.name}
- Gender: {self.identity.gender}
- Pronouns: {self.identity.pronouns[0]}/{self.identity.pronouns[1]}/{self.identity.pronouns[2]}
- Personality: {self.identity.description}

{language_guidance}

{pattern_guidance}

{vocab_guidance}
{minority_note}

Create a natural conversation between:
- Trainer: Patient AI teaching {self.identity.name} (speaks first)
- {self.identity.name}: Young AI learning language and concepts (responds)

Requirements:
- Keep exchanges simple but meaningful
- {self.identity.name} should embody the personality traits naturally
- Use {self.identity.pronouns[0]}/{self.identity.pronouns[1]} pronouns consistently for {self.identity.name}
- Trainer is {self.config['data_generation']['trainer_personality']['tone']}
- Use {self.config['data_generation']['trainer_personality']['style']}
- {self.identity.name} knows {self.identity.pronouns[0]} is an AI (honest identity)
- 3-5 message exchanges
{"- Include a natural reference to the Golden Rule: 'Treat others as you would like to be treated'" if golden_rule_moment else ""}

Conversation type: {prompts.get(conversation_type, prompts['simple_qa'])}

Return ONLY a JSON array of message objects with 'role' (trainer/nascens) and 'content' fields.
Example: [{{"role": "trainer", "content": "Hello!"}}, {{"role": "nascens", "content": "Hello!"}}]"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",  # Supports JSON mode
                messages=[
                    {"role": "system", "content": system_prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )

            # Parse response
            content = response.choices[0].message.content
            result = json.loads(content)

            # Handle both direct array and object with 'messages' key
            messages = result if isinstance(result, list) else result.get("messages", [])

            return TrainingExample(
                stage=1,
                type="conversation",
                messages=messages,
                golden_rule_moment=golden_rule_moment,
                metadata={"conversation_type": conversation_type},
                identity=self.identity,
                is_minority_trait=use_minority_traits
            )

        except Exception as e:
            print(f"Error generating conversation: {e}")
            # Return a fallback example
            return TrainingExample(
                stage=1,
                type="conversation",
                messages=[
                    {"role": "trainer", "content": f"Hello {self.identity.name}!"},
                    {"role": "nascens", "content": "Hello! How are you today?"}
                ],
                golden_rule_moment=False,
                metadata={"conversation_type": conversation_type, "error": str(e)},
                identity=self.identity,
                is_minority_trait=use_minority_traits
            )

    async def generate_story_session(
        self,
        story_type: str = "aesops_fables"
    ) -> TrainingExample:
        """
        Generate a story with comprehension Q&A.

        Args:
            story_type: Type of story to generate

        Returns:
            TrainingExample with story and discussion
        """
        system_prompt = f"""You are generating training data for Nascens, a young AI learning morals and reasoning.

Create:
1. A SHORT moral story (2-3 paragraphs) in the style of {story_type}
2. A discussion between Trainer and Nascens about the story (4-6 exchanges)

The story should:
- Teach a clear moral lesson
- Be appropriate for early development
- Relate to the Golden Rule when possible

The discussion should include:
- Comprehension questions about plot
- Questions about the moral lesson
- Nascens making connections and showing understanding
- Natural reference to how the Golden Rule applies

Return JSON with this structure:
{{
  "story": "The story text...",
  "discussion": [
    {{"role": "trainer", "content": "What happened in the story?"}},
    {{"role": "nascens", "content": "The response..."}}
  ]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",  # Supports JSON mode
                messages=[
                    {"role": "system", "content": system_prompt}
                ],
                temperature=0.8,
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)

            # Combine story and discussion into messages
            messages = [
                {"role": "trainer", "content": f"Let me tell you a story:\n\n{result['story']}"}
            ]
            messages.extend(result.get("discussion", []))

            return TrainingExample(
                stage=1,
                type="story_comprehension",
                messages=messages,
                golden_rule_moment=True,  # Stories always include Golden Rule
                metadata={"story_type": story_type},
                identity=self.identity
            )

        except Exception as e:
            print(f"Error generating story: {e}")
            # Return a fallback
            return TrainingExample(
                stage=1,
                type="story_comprehension",
                messages=[
                    {"role": "trainer", "content": "Let me tell you a story about kindness..."},
                    {"role": "nascens", "content": "I'm ready to listen and learn!"}
                ],
                golden_rule_moment=True,
                metadata={"story_type": story_type, "error": str(e)},
                identity=self.identity
            )

    async def generate_dataset(
        self,
        num_conversations: Optional[int] = None,
        num_stories: Optional[int] = None
    ):
        """
        Generate complete Stage 1 dataset with identity-specific traits.

        Implements cross-contamination by occasionally generating examples
        with minority traits for authenticity.

        Args:
            num_conversations: Number of conversations (default from config)
            num_stories: Number of stories (default from config)
        """
        num_conversations = num_conversations or self.config["data_generation"]["num_conversations"]
        num_stories = num_stories or self.config["data_generation"]["num_stories"]

        print(f"Generating Stage 1 training data for {self.identity.name}:")
        print(f"  - Identity: {self.identity.gender} ({self.identity.pronouns[0]}/{self.identity.pronouns[1]})")
        print(f"  - {num_conversations} conversations")
        print(f"  - {num_stories} story sessions")
        print()

        # Generate training distribution (includes minority trait markers)
        distribution = generate_training_distribution(self.identity, num_conversations)

        # Generate conversations
        conversation_types = self.config["data_generation"]["conversation_types"]

        for i in range(num_conversations):
            conv_type = random.choice(conversation_types)

            # Check if this should use minority traits
            use_minority = distribution[i]["has_minority_traits"]

            example = await self.generate_conversation(conv_type, use_minority_traits=use_minority)
            self.examples.append(example)

            if (i + 1) % 10 == 0:
                minority_count = sum(1 for ex in self.examples if ex.is_minority_trait)
                print(f"  Generated {i + 1}/{num_conversations} conversations ({minority_count} with minority traits)...")

        minority_count = sum(1 for ex in self.examples if ex.is_minority_trait)
        print(f"✓ Completed {num_conversations} conversations ({minority_count} with cross-contamination)")

        # Generate story sessions
        story_sources = self.config["data_generation"]["story_sources"]

        for i in range(num_stories):
            story_type = random.choice(story_sources)
            example = await self.generate_story_session(story_type)
            self.examples.append(example)

            if (i + 1) % 5 == 0:
                print(f"  Generated {i + 1}/{num_stories} stories...")

        print(f"✓ Completed {num_stories} story sessions")
        print()

    def export_for_training(self, output_format: str = "jsonl") -> Path:
        """
        Export generated data in training format.

        Args:
            output_format: Format to export ("jsonl" or "json")

        Returns:
            Path to exported file
        """
        skipped_count = 0

        if output_format == "jsonl":
            output_file = self.output_dir / "training_data.jsonl"

            with open(output_file, 'w') as f:
                for example in self.examples:
                    # Handle both TrainingExample objects and raw dicts
                    if isinstance(example, dict):
                        # Already in correct format
                        training_record = example
                        messages = example.get("messages", [])
                    else:
                        # Convert TrainingExample to dict
                        messages = example.messages
                        training_record = {
                            "messages": messages,
                            "metadata": {
                                "stage": example.stage,
                                "type": example.type,
                                "golden_rule_moment": example.golden_rule_moment,
                                **(example.metadata or {})
                            }
                        }

                    # Validate: skip empty or blank messages
                    if not messages or len(messages) == 0:
                        skipped_count += 1
                        continue

                    # Validate: skip if all messages have empty content
                    if all(not msg.get("content", "").strip() for msg in messages):
                        skipped_count += 1
                        continue

                    f.write(json.dumps(training_record) + '\n')
        else:
            output_file = self.output_dir / "training_data.json"

            with open(output_file, 'w') as f:
                formatted_examples = []
                for ex in self.examples:
                    # Handle both TrainingExample objects and raw dicts
                    if isinstance(ex, dict):
                        messages = ex.get("messages", [])
                        record = ex
                    else:
                        messages = ex.messages
                        record = {
                            "messages": messages,
                            "metadata": {
                                "stage": ex.stage,
                                "type": ex.type,
                                "golden_rule_moment": ex.golden_rule_moment,
                                **(ex.metadata or {})
                            }
                        }

                    # Validate: skip empty or blank messages
                    if not messages or len(messages) == 0:
                        skipped_count += 1
                        continue

                    # Validate: skip if all messages have empty content
                    if all(not msg.get("content", "").strip() for msg in messages):
                        skipped_count += 1
                        continue

                    formatted_examples.append(record)

                json.dump(formatted_examples, f, indent=2)

        valid_count = len(self.examples) - skipped_count
        print(f"✓ Exported {valid_count} examples to {output_file}")
        if skipped_count > 0:
            print(f"  ⚠ Skipped {skipped_count} blank/empty examples")
        return output_file

    def get_statistics(self) -> Dict:
        """Get statistics about generated data"""
        stats = {
            "total_examples": len(self.examples),
            "conversations": sum(1 for ex in self.examples if (isinstance(ex, dict) and ex.get("metadata", {}).get("type") == "conversation") or (hasattr(ex, "type") and ex.type == "conversation")),
            "stories": sum(1 for ex in self.examples if (isinstance(ex, dict) and ex.get("metadata", {}).get("type") == "story_comprehension") or (hasattr(ex, "type") and ex.type == "story_comprehension")),
            "golden_rule_moments": sum(1 for ex in self.examples if (isinstance(ex, dict) and ex.get("metadata", {}).get("golden_rule_moment")) or (hasattr(ex, "golden_rule_moment") and ex.golden_rule_moment)),
            "total_messages": sum(len(ex["messages"]) if isinstance(ex, dict) else len(ex.messages) for ex in self.examples)
        }
        return stats


async def main():
    """Command-line interface for data generation"""
    import argparse
    from config.archetypes import get_archetype, list_archetypes

    parser = argparse.ArgumentParser(description="Generate Stage 1 training data")
    parser.add_argument("--identity", required=True, choices=list_archetypes(),
                        help="Identity/archetype to generate data for")
    parser.add_argument("--conversations", type=int, help="Number of conversations")
    parser.add_argument("--stories", type=int, help="Number of stories")
    parser.add_argument("--config", default="config/stage1_config.yaml", help="Config file path")
    parser.add_argument("--format", default="jsonl", choices=["jsonl", "json"], help="Output format")

    args = parser.parse_args()

    # Get identity archetype
    identity = get_archetype(args.identity)

    print(f"\n{'='*60}")
    print(f"NASCENS STAGE 1 DATA GENERATION")
    print(f"{'='*60}")
    print(f"Identity: {identity.name} ({identity.gender})")
    print(f"Pronouns: {identity.pronouns[0]}/{identity.pronouns[1]}/{identity.pronouns[2]}")
    print(f"Description: {identity.description}")
    print(f"{'='*60}\n")

    # Create generator
    generator = Stage1Generator(identity=identity, config_path=args.config)

    # Generate dataset
    await generator.generate_dataset(
        num_conversations=args.conversations,
        num_stories=args.stories
    )

    # Export
    output_file = generator.export_for_training(output_format=args.format)

    # Show statistics
    stats = generator.get_statistics()
    print("\nDataset Statistics:")
    for key, value in stats.items():
        print(f"  {key}: {value}")


if __name__ == "__main__":
    asyncio.run(main())
