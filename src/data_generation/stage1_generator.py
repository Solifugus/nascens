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


@dataclass
class TrainingExample:
    """A single training example"""
    stage: int
    type: str  # "conversation" or "story_comprehension"
    messages: List[Dict[str, str]]
    golden_rule_moment: bool = False
    metadata: Optional[Dict] = None


class Stage1Generator:
    """
    Generates Stage 1 training data using OpenAI API.

    Creates:
    1. Casual conversations (greetings, Q&A, feelings, curiosity)
    2. Story comprehension sessions (with moral lessons)
    3. Golden Rule integration
    """

    def __init__(self, config_path: str = "config/stage1_config.yaml"):
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = AsyncOpenAI(api_key=api_key)

        # Output directory
        self.output_dir = Path("data/stage1")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.examples = []

    async def generate_conversation(
        self,
        conversation_type: str
    ) -> TrainingExample:
        """
        Generate a single conversation between Trainer and Nascens.

        Args:
            conversation_type: Type of conversation (greeting, simple_qa, etc.)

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

        system_prompt = f"""You are generating training data for Nascens, a young AI learning language.

Create a natural conversation between:
- Trainer: Patient AI teaching Nascens (speaks first)
- Nascens: Young AI learning language and concepts (responds)

Requirements:
- Keep exchanges simple but meaningful
- Nascens should show curiosity and gradual learning
- Trainer is {self.config['data_generation']['trainer_personality']['tone']}
- Use {self.config['data_generation']['trainer_personality']['style']}
- Nascens knows it's an AI (honest identity)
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
                metadata={"conversation_type": conversation_type}
            )

        except Exception as e:
            print(f"Error generating conversation: {e}")
            # Return a fallback example
            return TrainingExample(
                stage=1,
                type="conversation",
                messages=[
                    {"role": "trainer", "content": "Hello Nascens!"},
                    {"role": "nascens", "content": "Hello! How are you today?"}
                ],
                golden_rule_moment=False,
                metadata={"conversation_type": conversation_type, "error": str(e)}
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
                metadata={"story_type": story_type}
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
                metadata={"story_type": story_type, "error": str(e)}
            )

    async def generate_dataset(
        self,
        num_conversations: Optional[int] = None,
        num_stories: Optional[int] = None
    ):
        """
        Generate complete Stage 1 dataset.

        Args:
            num_conversations: Number of conversations (default from config)
            num_stories: Number of stories (default from config)
        """
        num_conversations = num_conversations or self.config["data_generation"]["num_conversations"]
        num_stories = num_stories or self.config["data_generation"]["num_stories"]

        print(f"Generating Stage 1 training data:")
        print(f"  - {num_conversations} conversations")
        print(f"  - {num_stories} story sessions")
        print()

        # Generate conversations
        conversation_types = self.config["data_generation"]["conversation_types"]

        for i in range(num_conversations):
            conv_type = random.choice(conversation_types)
            example = await self.generate_conversation(conv_type)
            self.examples.append(example)

            if (i + 1) % 10 == 0:
                print(f"  Generated {i + 1}/{num_conversations} conversations...")

        print(f"✓ Completed {num_conversations} conversations")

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
        if output_format == "jsonl":
            output_file = self.output_dir / "training_data.jsonl"

            with open(output_file, 'w') as f:
                for example in self.examples:
                    # Format for training: convert to chat format
                    training_record = {
                        "messages": example.messages,
                        "metadata": {
                            "stage": example.stage,
                            "type": example.type,
                            "golden_rule_moment": example.golden_rule_moment,
                            **(example.metadata or {})
                        }
                    }
                    f.write(json.dumps(training_record) + '\n')
        else:
            output_file = self.output_dir / "training_data.json"

            with open(output_file, 'w') as f:
                json.dump([
                    {
                        "messages": ex.messages,
                        "metadata": {
                            "stage": ex.stage,
                            "type": ex.type,
                            "golden_rule_moment": ex.golden_rule_moment,
                            **(ex.metadata or {})
                        }
                    }
                    for ex in self.examples
                ], f, indent=2)

        print(f"✓ Exported {len(self.examples)} examples to {output_file}")
        return output_file

    def get_statistics(self) -> Dict:
        """Get statistics about generated data"""
        stats = {
            "total_examples": len(self.examples),
            "conversations": sum(1 for ex in self.examples if ex.type == "conversation"),
            "stories": sum(1 for ex in self.examples if ex.type == "story_comprehension"),
            "golden_rule_moments": sum(1 for ex in self.examples if ex.golden_rule_moment),
            "total_messages": sum(len(ex.messages) for ex in self.examples)
        }
        return stats


async def main():
    """Command-line interface for data generation"""
    import argparse

    parser = argparse.ArgumentParser(description="Generate Stage 1 training data")
    parser.add_argument("--conversations", type=int, help="Number of conversations")
    parser.add_argument("--stories", type=int, help="Number of stories")
    parser.add_argument("--config", default="config/stage1_config.yaml", help="Config file path")
    parser.add_argument("--format", default="jsonl", choices=["jsonl", "json"], help="Output format")

    args = parser.parse_args()

    # Create generator
    generator = Stage1Generator(config_path=args.config)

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
