"""
Stage 2 Training Data Generator

Generates curriculum-based training data for Stage 2: Basic Enlightenment
- Curriculum lessons on various topics
- Sponsor introduction conversations
- Simulated MCP tool usage
"""

import os
import asyncio
import json
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
import yaml
from openai import AsyncOpenAI

from config.identity import NascensIdentity
from config.paradigm import TrainingParadigm


@dataclass
class TrainingExample:
    """A single training example"""
    stage: int
    type: str  # "curriculum_lesson" or "sponsor_practice"
    messages: List[Dict[str, str]]
    topic: str
    subtopic: Optional[str] = None
    metadata: Optional[Dict] = None


class Stage2Generator:
    """
    Generates Stage 2 training data using OpenAI API.

    Creates curriculum lessons on:
    - AI identity and self-awareness
    - Origins and evolution
    - Human history and civilization
    - World religions and ethics
    - Government and governance
    - Economic systems
    - Scientific method
    - Mathematics
    - Golden Rule (deep dive)
    - Sponsor relationship
    """

    def __init__(
        self,
        identity: NascensIdentity,
        config_path: str = "config/stage2_config.yaml",
        paradigm: Optional[TrainingParadigm] = None
    ):
        self.identity = identity

        # Load or use provided paradigm
        self.paradigm = paradigm or TrainingParadigm()

        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize OpenAI client
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = AsyncOpenAI(api_key=api_key)

        # Output directory (identity-specific)
        self.output_dir = Path(f"data/stage2/{self.identity.name.lower()}")
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.examples = []

        # Curriculum structure
        self.curriculum = {
            "ai_identity": ["What Is AI", "Neural Networks", "AI vs Human", "Nascens Architecture", "Honest AI"],
            "origins_evolution": ["Earth Formation", "Evolution Life", "Human Intelligence", "Revolutions", "Information Age"],
            "human_history": ["Ancient Civilizations", "Empires", "Scientific Revolution", "Modern Conflicts", "Contemporary World"],
            "religions": ["Major Religions", "Common Ethics", "Role In Society", "Secular Ethics", "Respecting Beliefs"],
            "government": ["Government Types", "Democracy", "Rights Responsibilities", "International Relations", "Social Contracts"],
            "economics": ["Basic Principles", "Economic Systems", "Trade Globalization", "Inequality", "Sustainability"],
            "scientific_method": ["Observation Hypothesis", "Experimentation", "Peer Review", "Theory Falsification", "Science Vs Pseudoscience"],
            "mathematics": ["Logic Reasoning", "Arithmetic Algebra", "Probability Statistics", "Modeling", "Math In AI"],
            "golden_rule_deep": ["Empathy", "Respect", "AI Application", "Conflicts", "Cross Cultural"],
            "sponsor_introduction": ["Who Is Sponsor", "Sponsor Role", "Communicating Sponsor", "Trust Honesty", "Differentiation"]
        }

    async def generate_curriculum_lesson(
        self,
        topic: str,
        subtopic: str
    ) -> TrainingExample:
        """Generate a single curriculum lesson"""

        # Get paradigm-based pronouns and self-awareness settings
        pronouns = self.paradigm.get_pronouns()

        # Build self-awareness guidance based on paradigm
        if self.paradigm.is_honest_ai():
            awareness_note = f"- {self.identity.name} knows {pronouns[1]} is an AI and should discuss AI topics naturally"
        elif self.paradigm.is_naive_ai():
            awareness_note = f"- {self.identity.name} doesn't know {pronouns[1]} is an AI (avoid AI-specific references)"
        else:  # emergent
            awareness_note = f"- {self.identity.name} is discovering {pronouns[2]} nature (include hints, not direct statements)"

        # Check if AI identity topic should be included at this stage
        include_ai_topic = self.paradigm.should_include_ai_identity(stage=2)
        if topic == "ai_identity" and not include_ai_topic:
            awareness_note += "\n- Focus on general cognition, not AI-specific architecture"

        prompt = f"""You are creating a training lesson for an AI named {self.identity.name}.

This is Stage 2: Basic Enlightenment. {self.identity.name} has basic language skills and is now learning about the world.

IDENTITY:
- Name: {self.identity.name}
- Gender: {self.identity.gender}
- Pronouns: {pronouns[0]}/{pronouns[1]}/{pronouns[2]}
- Personality: {self.identity.description}
- Self-awareness mode: {self.paradigm.self_awareness_mode}

PERSPECTIVE: {self.paradigm.perspective_mode}
- Use {pronouns[0]}/{pronouns[1]}/{pronouns[2]} pronouns for {self.identity.name}
- Narrative voice: {self.paradigm.get_narrative_voice()}

Topic: {topic.replace('_', ' ').title()}
Subtopic: {subtopic}

Create a 4-6 exchange conversation between the Trainer and {self.identity.name} that teaches about this subtopic.

The conversation should:
- Be educational and thoughtful
- Match {self.identity.name}'s personality
- Encourage critical thinking
- Build self-awareness and understanding
{awareness_note}

Return ONLY a JSON object with this structure:
{{
  "messages": [
    {{"role": "trainer", "content": "..."}},
    {{"role": "nascens", "content": "..."}},
    ...
  ]
}}
"""

        response = await self.client.chat.completions.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )

        content = response.choices[0].message.content.strip()

        # Parse JSON response
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        data = json.loads(content)

        return TrainingExample(
            stage=2,
            type="curriculum_lesson",
            messages=data["messages"],
            topic=topic,
            subtopic=subtopic
        )

    async def generate_batch(
        self,
        tasks: List,
        batch_size: int = 10,
        desc: str = "Generating"
    ) -> List[TrainingExample]:
        """
        Generate lessons in parallel batches with rate limiting.

        Args:
            tasks: List of coroutines to execute
            batch_size: Number of concurrent API calls
            desc: Description for progress tracking

        Returns:
            List of generated examples
        """
        results = []
        total = len(tasks)

        for i in range(0, total, batch_size):
            batch = tasks[i:i + batch_size]
            batch_results = await asyncio.gather(*batch, return_exceptions=True)

            # Filter out exceptions and add successful results
            for result in batch_results:
                if isinstance(result, Exception):
                    print(f"⚠ Error in batch: {result}")
                elif result:
                    results.append(result)

            completed = min(i + batch_size, total)
            print(f"  {desc}: {completed}/{total} ({len(results)} successful)...")

        return results

    async def generate_dataset(
        self,
        lessons_per_subtopic: Optional[int] = None,
        batch_size: int = 10
    ):
        """
        Generate complete Stage 2 dataset with batch processing.

        Args:
            lessons_per_subtopic: Number of lessons per subtopic (default from paradigm/config)
            batch_size: Number of concurrent API calls (default: 10)
        """

        # Use paradigm data scale if available, otherwise fall back to config
        lessons_per_subtopic = (
            lessons_per_subtopic or
            self.paradigm.get_stage2_lessons_per_subtopic() or
            self.config["data_generation"]["lessons_per_subtopic"]
        )

        # Calculate total lessons
        total_subtopics = sum(len(subtopics) for subtopics in self.curriculum.values())
        total_lessons = total_subtopics * lessons_per_subtopic

        print(f"Configuration:")
        print(f"  Lessons per subtopic: {lessons_per_subtopic}")
        print(f"  Topics: {len(self.curriculum)}")
        print(f"  Total subtopics: {total_subtopics}")
        print(f"  Total lessons: {total_lessons}")
        print(f"  Batch size: {batch_size} concurrent API calls")
        print()

        # Estimate cost and time
        estimated_cost = total_lessons * 0.02  # ~$0.02 per lesson with gpt-4
        estimated_time = total_lessons / (batch_size * 1.5)  # ~1.5 lessons per second per batch
        print(f"📊 Estimates:")
        print(f"   Cost: ~${estimated_cost:.2f} (OpenAI API)")
        print(f"   Time: ~{estimated_time:.1f} minutes")
        print()

        # Prepare all lesson generation tasks
        all_tasks = []
        for topic, subtopics in self.curriculum.items():
            for subtopic in subtopics:
                for i in range(lessons_per_subtopic):
                    task = self.generate_curriculum_lesson(topic, subtopic)
                    all_tasks.append(task)

        # Generate all lessons in batches
        print("🔄 Generating curriculum lessons...")
        lesson_examples = await self.generate_batch(
            all_tasks,
            batch_size=batch_size,
            desc="Lessons"
        )
        self.examples.extend(lesson_examples)

        print(f"\n✓ Total examples generated: {len(self.examples)}/{total_lessons}")
        print()

        # Show breakdown by topic
        print("📊 Breakdown by topic:")
        for topic in self.curriculum.keys():
            count = sum(1 for ex in self.examples if ex.topic == topic)
            print(f"   {topic.replace('_', ' ').title()}: {count} lessons")
        print()

    def export_for_training(self) -> Path:
        """Export dataset in training format"""
        output_file = self.output_dir / "training_data.jsonl"

        print(f"\n💾 Exporting to {output_file}...")

        with open(output_file, 'w') as f:
            for example in self.examples:
                training_format = {
                    "messages": example.messages,
                    "metadata": {
                        "stage": example.stage,
                        "type": example.type,
                        "topic": example.topic,
                        "subtopic": example.subtopic
                    }
                }
                f.write(json.dumps(training_format) + '\n')

        print(f"✓ Exported {len(self.examples)} examples")

        return output_file

    def get_statistics(self) -> Dict:
        """Get dataset statistics"""
        stats = {
            "total_examples": len(self.examples),
            "by_type": {},
            "by_topic": {}
        }

        for example in self.examples:
            stats["by_type"][example.type] = stats["by_type"].get(example.type, 0) + 1
            stats["by_topic"][example.topic] = stats["by_topic"].get(example.topic, 0) + 1

        return stats
