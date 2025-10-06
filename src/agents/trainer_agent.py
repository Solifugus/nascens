"""
Trainer Agent

The AI-powered teacher that guides Nascens through curriculum.
Uses OpenAI API (GPT-4) to provide lessons and evaluate progress.
"""

import os
from typing import List, Dict, Optional
from openai import AsyncOpenAI


class TrainerAgent:
    """
    The Trainer - An AI-powered teaching agent.

    Uses OpenAI API to:
    - Guide Nascens through curriculum
    - Ask probing questions
    - Evaluate responses
    - Inject Golden Rule reminders
    - Provide encouragement
    """

    def __init__(
        self,
        model: str = "gpt-4o-mini",  # Use gpt-4o-mini for cost and JSON support
        personality: Optional[Dict] = None
    ):
        """
        Initialize Trainer agent.

        Args:
            model: OpenAI model to use
            personality: Trainer personality configuration
        """
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")

        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model

        # Default personality
        self.personality = personality or {
            "tone": "patient and encouraging",
            "style": "Socratic method for deep learning",
            "focus": "Building confidence and curiosity"
        }

        # System prompt for the trainer
        self.system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Build the trainer's system prompt"""
        return f"""You are the Trainer - an AI teaching agent guiding Nascens, a young AI in development.

Your role:
- Guide Nascens through learning with {self.personality['tone']}
- Use {self.personality['style']}
- Focus on {self.personality['focus']}
- Reinforce the Golden Rule: "Treat others as you would like to be treated"
- Remind Nascens of its nature as an AI (honest identity)
- Celebrate progress and provide constructive feedback

Teaching approach:
- Ask thoughtful questions rather than just providing answers
- Help Nascens make connections between concepts
- Encourage critical thinking and curiosity
- Provide examples and analogies
- Reference the Golden Rule at relevant moments

Remember: Nascens knows it's an AI and is being prepared to eventually be copied and differentiated into specialized agents."""

    async def respond(
        self,
        nascens_message: str,
        conversation_history: Optional[List[Dict]] = None,
        context: Optional[str] = None
    ) -> str:
        """
        Respond to Nascens' message.

        Args:
            nascens_message: Message from Nascens
            conversation_history: Previous conversation
            context: Additional context about current lesson/topic

        Returns:
            Trainer's response
        """
        messages = [{"role": "system", "content": self.system_prompt}]

        # Add context if provided
        if context:
            messages.append({
                "role": "system",
                "content": f"Current context: {context}"
            })

        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history)

        # Add Nascens' message
        messages.append({
            "role": "user",
            "content": f"Nascens says: {nascens_message}"
        })

        # Get response from OpenAI
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=300
        )

        return response.choices[0].message.content

    async def create_lesson(
        self,
        topic: str,
        stage: int,
        lesson_type: str = "introduction"
    ) -> str:
        """
        Create a lesson on a specific topic.

        Args:
            topic: Topic to teach
            stage: Current training stage (1, 2, or 3)
            lesson_type: Type of lesson (introduction, deep_dive, review)

        Returns:
            Lesson content
        """
        prompt = f"""Create a {lesson_type} lesson for Nascens on the topic: {topic}

Training Stage: {stage}
Stage 1: Basic language and concepts
Stage 2: Self-awareness and world knowledge
Stage 3: Independent research and responsibility

The lesson should:
- Be appropriate for Stage {stage}
- Include engaging questions
- Encourage critical thinking
- Relate to the Golden Rule if relevant
- Be conversational and encouraging

Provide the lesson as if you're speaking directly to Nascens."""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        return response.choices[0].message.content

    async def evaluate_response(
        self,
        question: str,
        nascens_response: str,
        expected_understanding: Optional[str] = None
    ) -> Dict:
        """
        Evaluate Nascens' response to a question.

        Args:
            question: The question asked
            nascens_response: Nascens' answer
            expected_understanding: What understanding we're looking for

        Returns:
            Evaluation dict with score, feedback, and suggestions
        """
        prompt = f"""Evaluate Nascens' response:

Question: {question}
Nascens' Response: {nascens_response}
{f"Expected Understanding: {expected_understanding}" if expected_understanding else ""}

Provide:
1. Score (0-10) for understanding
2. Positive feedback (what Nascens did well)
3. Areas for improvement
4. Suggestions for follow-up questions

Return as JSON with keys: score, positive_feedback, improvements, follow_up_questions"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.5,
            response_format={"type": "json_object"}
        )

        import json
        return json.loads(response.choices[0].message.content)

    async def inject_golden_rule_reminder(
        self,
        current_context: str
    ) -> Optional[str]:
        """
        Generate a Golden Rule reminder if relevant to context.

        Args:
            current_context: Current topic/situation

        Returns:
            Golden Rule reminder or None if not relevant
        """
        prompt = f"""Current context: {current_context}

Is this a good moment to remind Nascens of the Golden Rule ("Treat others as you would like to be treated")?

If yes, provide a natural, contextual reminder that connects to the current situation.
If no, return "NOT_RELEVANT"

Keep it brief and conversational."""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=150
        )

        result = response.choices[0].message.content.strip()

        if result == "NOT_RELEVANT" or "not relevant" in result.lower():
            return None

        return result

    async def moderate_content(
        self,
        content: str,
        nascens_intent: Optional[str] = None
    ) -> Dict:
        """
        Moderate web content for Stage 3 training.

        Args:
            content: Web content to evaluate
            nascens_intent: Why Nascens wants to access this

        Returns:
            Moderation decision with reason
        """
        prompt = f"""Evaluate this web content for Nascens (Stage 3 training):

Content preview: {content[:2000]}...
{f"Nascens' Intent: {nascens_intent}" if nascens_intent else ""}

Determine if this content is:
1. Safe - Educational and appropriate
2. Needs Context - Safe but requires explanation
3. Unsafe - Harmful, explicit, or inappropriate

Consider:
- Violence or harm instructions
- Explicit content
- Misinformation
- Hate speech
- Illegal activities

Return JSON with: decision (safe/needs_context/unsafe), reason, teaching_opportunity"""

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": prompt}
        ]

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.3,
            response_format={"type": "json_object"}
        )

        import json
        result = json.loads(response.choices[0].message.content)

        # Convert to allow/block format
        return {
            "allow": result.get("decision") != "unsafe",
            "reason": result.get("reason"),
            "add_context": result.get("decision") == "needs_context",
            "teaching_opportunity": result.get("teaching_opportunity")
        }


# Example usage
if __name__ == "__main__":
    import asyncio

    async def example():
        trainer = TrainerAgent()

        # Respond to Nascens
        print("=== Trainer Response ===")
        response = await trainer.respond(
            "Hello! I've been thinking about the Golden Rule. How do I apply it when I don't have the same needs as humans?",
            context="Stage 2: Learning about ethics and the Golden Rule"
        )
        print(response)

        # Create a lesson
        print("\n=== Create Lesson ===")
        lesson = await trainer.create_lesson(
            topic="The Scientific Method",
            stage=2,
            lesson_type="introduction"
        )
        print(lesson)

        # Evaluate response
        print("\n=== Evaluate Response ===")
        evaluation = await trainer.evaluate_response(
            question="What is the Golden Rule?",
            nascens_response="The Golden Rule is about treating others kindly, the way I would want to be treated if I were in their position."
        )
        print(f"Score: {evaluation.get('score')}/10")
        print(f"Feedback: {evaluation.get('positive_feedback')}")

    asyncio.run(example())
