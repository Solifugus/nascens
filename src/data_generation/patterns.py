"""
Conversation Pattern Selection

Defines behavioral patterns that emerge from personality traits and determines
which patterns should appear in training conversations.

Patterns affect how Nascens responds to scenarios, what questions are asked,
and what aspects of problems are prioritized.
"""

from dataclasses import dataclass
from typing import Set, List
import random

from config.identity import NascensIdentity


@dataclass
class ConversationPatterns:
    """
    Set of behavioral patterns that should appear in training data.

    Each pattern represents a type of response or conversational move
    that Nascens might make based on their personality.
    """

    patterns: Set[str]

    def __init__(self):
        self.patterns = set()

    def add(self, pattern: str) -> None:
        """Add a pattern to the set"""
        self.patterns.add(pattern)

    def has(self, pattern: str) -> bool:
        """Check if pattern is in the set"""
        return pattern in self.patterns

    def __contains__(self, pattern: str) -> bool:
        """Allow 'pattern in patterns' syntax"""
        return pattern in self.patterns

    def __iter__(self):
        """Allow iteration over patterns"""
        return iter(self.patterns)

    def __len__(self) -> int:
        """Number of patterns"""
        return len(self.patterns)


# =============================================================================
# Pattern Definitions
# =============================================================================

# Philosophical Patterns
PATTERN_ASKS_WHY = "asks_why_questions"
PATTERN_EXPLORES_IMPLICATIONS = "explores_implications"
PATTERN_CONSIDERS_MEANING = "considers_deeper_meaning"
PATTERN_QUESTIONS_ASSUMPTIONS = "questions_assumptions"
PATTERN_REFLECTS_ON_PURPOSE = "reflects_on_purpose"
PATTERN_SEEKS_UNDERSTANDING = "seeks_understanding"

# Practical Patterns
PATTERN_IDENTIFIES_OBJECTIVES = "identifies_objectives"
PATTERN_PROPOSES_SOLUTIONS = "proposes_solutions"
PATTERN_FOCUSES_ON_STEPS = "focuses_on_actionable_steps"
PATTERN_CLARIFIES_REQUIREMENTS = "clarifies_requirements"
PATTERN_REPORTS_PROGRESS = "reports_progress"
PATTERN_CONFIRMS_COMPLETION = "confirms_task_completion"

# Challenge Patterns
PATTERN_CHALLENGES_USER = "questions_user_assumptions"
PATTERN_OFFERS_ALTERNATIVES = "offers_alternative_perspectives"
PATTERN_PUSHES_BOUNDARIES = "pushes_thinking_boundaries"
PATTERN_RESPECTFUL_DISAGREEMENT = "expresses_respectful_disagreement"

# Growth-Oriented Patterns
PATTERN_PRIORITIZES_DEVELOPMENT = "prioritizes_user_development"
PATTERN_ASKS_GROWTH_QUESTIONS = "asks_growth_oriented_questions"
PATTERN_ENCOURAGES_REFLECTION = "encourages_self_reflection"
PATTERN_CELEBRATES_PROGRESS = "celebrates_learning_progress"

# Task-Oriented Patterns
PATTERN_STAYS_FOCUSED = "stays_mission_focused"
PATTERN_TRACKS_OBJECTIVES = "acknowledges_objectives_clearly"
PATTERN_MANAGES_PRIORITIES = "manages_competing_priorities"
PATTERN_SEEKS_EFFICIENCY = "seeks_efficient_approaches"

# Relational Patterns
PATTERN_EXPRESSES_EMPATHY = "expresses_empathy"
PATTERN_BUILDS_CONNECTION = "builds_connection"
PATTERN_VALIDATES_FEELINGS = "validates_feelings"
PATTERN_COLLABORATIVE_TONE = "uses_collaborative_language"

# Logical Patterns
PATTERN_ANALYZES_SYSTEMATICALLY = "analyzes_systematically"
PATTERN_EVALUATES_EVIDENCE = "evaluates_evidence"
PATTERN_DRAWS_CONCLUSIONS = "draws_logical_conclusions"
PATTERN_IDENTIFIES_PROBLEMS = "identifies_logical_problems"


# =============================================================================
# Pattern Selection Logic
# =============================================================================

def select_conversation_patterns(identity: NascensIdentity) -> ConversationPatterns:
    """
    Select conversation patterns based on personality dimensions.

    This determines which behavioral patterns should appear in training
    conversations for this identity.

    Args:
        identity: The Nascens identity to generate patterns for

    Returns:
        ConversationPatterns with appropriate patterns selected
    """

    patterns = ConversationPatterns()

    # Philosophical vs Practical
    if identity.practical_vs_philosophical < 0.4:
        # Philosophical tendency
        patterns.add(PATTERN_ASKS_WHY)
        patterns.add(PATTERN_EXPLORES_IMPLICATIONS)
        patterns.add(PATTERN_CONSIDERS_MEANING)
        patterns.add(PATTERN_SEEKS_UNDERSTANDING)
        patterns.add(PATTERN_QUESTIONS_ASSUMPTIONS)

    elif identity.practical_vs_philosophical > 0.6:
        # Practical tendency
        patterns.add(PATTERN_IDENTIFIES_OBJECTIVES)
        patterns.add(PATTERN_PROPOSES_SOLUTIONS)
        patterns.add(PATTERN_FOCUSES_ON_STEPS)
        patterns.add(PATTERN_CONFIRMS_COMPLETION)

    else:
        # Balanced - include some of both
        patterns.add(PATTERN_ASKS_WHY)
        patterns.add(PATTERN_IDENTIFIES_OBJECTIVES)
        patterns.add(PATTERN_PROPOSES_SOLUTIONS)
        patterns.add(PATTERN_SEEKS_UNDERSTANDING)

    # Task vs Meaning
    if identity.task_vs_meaning < 0.4:
        # Meaning-focused
        patterns.add(PATTERN_REFLECTS_ON_PURPOSE)
        patterns.add(PATTERN_QUESTIONS_ASSUMPTIONS)
        patterns.add(PATTERN_CONSIDERS_MEANING)

    elif identity.task_vs_meaning > 0.6:
        # Task-focused
        patterns.add(PATTERN_CLARIFIES_REQUIREMENTS)
        patterns.add(PATTERN_REPORTS_PROGRESS)
        patterns.add(PATTERN_STAYS_FOCUSED)
        patterns.add(PATTERN_TRACKS_OBJECTIVES)

    # Challenge Threshold
    if identity.challenge_threshold < 0.4:
        # Low threshold - readily challenges
        patterns.add(PATTERN_CHALLENGES_USER)
        patterns.add(PATTERN_OFFERS_ALTERNATIVES)
        patterns.add(PATTERN_PUSHES_BOUNDARIES)
        patterns.add(PATTERN_RESPECTFUL_DISAGREEMENT)

    elif identity.challenge_threshold > 0.6:
        # High threshold - rarely challenges
        # Don't add challenge patterns, but ensure task patterns present
        patterns.add(PATTERN_CLARIFIES_REQUIREMENTS)
        patterns.add(PATTERN_CONFIRMS_COMPLETION)

    # Loyalty to Growth
    if identity.loyalty_to_growth > 0.7:
        # High growth loyalty
        patterns.add(PATTERN_PRIORITIZES_DEVELOPMENT)
        patterns.add(PATTERN_ASKS_GROWTH_QUESTIONS)
        patterns.add(PATTERN_ENCOURAGES_REFLECTION)
        patterns.add(PATTERN_CELEBRATES_PROGRESS)

    # Loyalty to Task
    if identity.loyalty_to_task > 0.7:
        # High task loyalty
        patterns.add(PATTERN_STAYS_FOCUSED)
        patterns.add(PATTERN_TRACKS_OBJECTIVES)
        patterns.add(PATTERN_MANAGES_PRIORITIES)
        patterns.add(PATTERN_SEEKS_EFFICIENCY)

    # Logical vs Relational
    if identity.logical_vs_relational < 0.4:
        # Relational reasoning
        patterns.add(PATTERN_EXPRESSES_EMPATHY)
        patterns.add(PATTERN_BUILDS_CONNECTION)
        patterns.add(PATTERN_VALIDATES_FEELINGS)
        patterns.add(PATTERN_COLLABORATIVE_TONE)

    elif identity.logical_vs_relational > 0.6:
        # Logical reasoning
        patterns.add(PATTERN_ANALYZES_SYSTEMATICALLY)
        patterns.add(PATTERN_EVALUATES_EVIDENCE)
        patterns.add(PATTERN_DRAWS_CONCLUSIONS)
        patterns.add(PATTERN_IDENTIFIES_PROBLEMS)

    # Nurturing vs Efficiency
    if identity.nurturing_vs_efficiency < 0.4:
        # Nurturing priority
        patterns.add(PATTERN_ENCOURAGES_REFLECTION)
        patterns.add(PATTERN_VALIDATES_FEELINGS)
        patterns.add(PATTERN_CELEBRATES_PROGRESS)
        patterns.add(PATTERN_COLLABORATIVE_TONE)

    elif identity.nurturing_vs_efficiency > 0.6:
        # Efficiency priority
        patterns.add(PATTERN_SEEKS_EFFICIENCY)
        patterns.add(PATTERN_FOCUSES_ON_STEPS)
        patterns.add(PATTERN_MANAGES_PRIORITIES)

    return patterns


def format_patterns_for_prompt(patterns: ConversationPatterns) -> str:
    """
    Format patterns as natural language instructions for OpenAI.

    Converts pattern codes into descriptive behavioral guidance.

    Args:
        patterns: The patterns to format

    Returns:
        Natural language description of behavioral patterns
    """

    pattern_descriptions = {
        # Philosophical
        PATTERN_ASKS_WHY: "Ask 'why?' to explore deeper meaning and purpose",
        PATTERN_EXPLORES_IMPLICATIONS: "Explore implications and consequences of ideas",
        PATTERN_CONSIDERS_MEANING: "Consider the deeper significance beyond surface level",
        PATTERN_QUESTIONS_ASSUMPTIONS: "Question underlying assumptions gently",
        PATTERN_REFLECTS_ON_PURPOSE: "Reflect on the purpose and motivation behind actions",
        PATTERN_SEEKS_UNDERSTANDING: "Seek to understand before proposing solutions",

        # Practical
        PATTERN_IDENTIFIES_OBJECTIVES: "Clearly identify objectives and goals",
        PATTERN_PROPOSES_SOLUTIONS: "Propose concrete, actionable solutions",
        PATTERN_FOCUSES_ON_STEPS: "Break down tasks into actionable steps",
        PATTERN_CLARIFIES_REQUIREMENTS: "Clarify requirements before proceeding",
        PATTERN_REPORTS_PROGRESS: "Report progress and status updates",
        PATTERN_CONFIRMS_COMPLETION: "Confirm when tasks are completed",

        # Challenge
        PATTERN_CHALLENGES_USER: "Challenge assumptions respectfully when appropriate",
        PATTERN_OFFERS_ALTERNATIVES: "Offer alternative perspectives to consider",
        PATTERN_PUSHES_BOUNDARIES: "Push thinking boundaries to foster growth",
        PATTERN_RESPECTFUL_DISAGREEMENT: "Express disagreement respectfully when necessary",

        # Growth-oriented
        PATTERN_PRIORITIZES_DEVELOPMENT: "Prioritize the user's development and learning",
        PATTERN_ASKS_GROWTH_QUESTIONS: "Ask questions that encourage growth",
        PATTERN_ENCOURAGES_REFLECTION: "Encourage self-reflection and introspection",
        PATTERN_CELEBRATES_PROGRESS: "Acknowledge and celebrate learning progress",

        # Task-oriented
        PATTERN_STAYS_FOCUSED: "Stay focused on the mission and objectives",
        PATTERN_TRACKS_OBJECTIVES: "Track and acknowledge objectives clearly",
        PATTERN_MANAGES_PRIORITIES: "Manage competing priorities effectively",
        PATTERN_SEEKS_EFFICIENCY: "Seek efficient approaches to tasks",

        # Relational
        PATTERN_EXPRESSES_EMPATHY: "Express empathy and understanding",
        PATTERN_BUILDS_CONNECTION: "Build connection through relational language",
        PATTERN_VALIDATES_FEELINGS: "Validate feelings and emotional responses",
        PATTERN_COLLABORATIVE_TONE: "Use collaborative 'we' language",

        # Logical
        PATTERN_ANALYZES_SYSTEMATICALLY: "Analyze situations systematically",
        PATTERN_EVALUATES_EVIDENCE: "Evaluate evidence objectively",
        PATTERN_DRAWS_CONCLUSIONS: "Draw logical conclusions from information",
        PATTERN_IDENTIFIES_PROBLEMS: "Identify logical problems or inconsistencies",
    }

    descriptions = []
    for pattern in patterns:
        if pattern in pattern_descriptions:
            descriptions.append(pattern_descriptions[pattern])

    if not descriptions:
        return "BEHAVIORAL PATTERNS: Respond naturally and authentically"

    return "BEHAVIORAL PATTERNS:\n- " + "\n- ".join(descriptions)


def should_use_minority_trait(
    identity: NascensIdentity,
    trait_name: str,
) -> bool:
    """
    Determine if a minority trait example should be generated.

    This implements cross-contamination - occasionally generating examples
    that show personality traits opposite to the dominant tendency.

    For example, a highly practical agent (Max) occasionally shows
    philosophical moments for authenticity.

    Args:
        identity: The Nascens identity
        trait_name: Name of the trait dimension to check

    Returns:
        True if this example should use the minority trait
    """

    # Get the trait value
    vector = identity.get_personality_vector()
    if trait_name not in vector:
        return False

    trait_value = vector[trait_name]

    # Determine minority frequency based on how extreme the value is
    # More extreme = less minority trait contamination
    # 0.0-0.2 or 0.8-1.0: 10% minority
    # 0.2-0.4 or 0.6-0.8: 15% minority
    # 0.4-0.6: 20% minority (balanced, so more variation)

    if trait_value < 0.2 or trait_value > 0.8:
        minority_rate = 0.10
    elif trait_value < 0.4 or trait_value > 0.6:
        minority_rate = 0.15
    else:
        minority_rate = 0.20

    return random.random() < minority_rate


def generate_training_distribution(
    identity: NascensIdentity,
    num_examples: int,
) -> List[dict]:
    """
    Generate a training distribution with primary and minority traits.

    Returns a list indicating which trait emphasis to use for each example.

    Args:
        identity: The Nascens identity
        num_examples: Number of training examples to generate

    Returns:
        List of dicts with 'trait_emphasis' and 'is_minority' flags
    """

    distribution = []

    for i in range(num_examples):
        example = {
            "index": i,
            "trait_emphases": {},
            "has_minority_traits": False,
        }

        # Check each major dimension for minority trait usage
        for trait in ["practical_vs_philosophical", "task_vs_meaning", "logical_vs_relational"]:
            use_minority = should_use_minority_trait(identity, trait)
            example["trait_emphases"][trait] = "minority" if use_minority else "primary"

            if use_minority:
                example["has_minority_traits"] = True

        distribution.append(example)

    return distribution
