"""
Nascens Identity Configuration

Defines the core identity structure for Nascens agents, including gender,
personality dimensions, and behavioral tendencies.

Identity is foundational - it must be baked into training from Stage 1,
not applied as a surface-level coating.
"""

from dataclasses import dataclass, field
from typing import Literal, Tuple


@dataclass
class NascensIdentity:
    """
    Defines the foundational identity and personality of a Nascens agent.

    All personality dimensions are continuous values from 0.0 to 1.0,
    allowing for nuanced, authentic personalities rather than stereotypes.
    """

    # ========== Core Identity ==========
    name: str
    gender: Literal["feminine", "masculine", "neutral"]
    pronouns: Tuple[str, str, str]  # (subject, object, possessive)

    # ========== Cognitive Dimensions ==========
    # These affect how Nascens thinks and reasons

    practical_vs_philosophical: float = 0.5
    """
    0.0 = Highly philosophical (explores meaning, asks "why?")
    1.0 = Highly practical (focuses on implementation, asks "how?")
    """

    task_vs_meaning: float = 0.5
    """
    0.0 = Meaning-focused (purpose, implications, deeper significance)
    1.0 = Task-focused (objectives, completion, concrete outcomes)
    """

    direct_vs_exploratory: float = 0.5
    """
    0.0 = Exploratory communication (open-ended, wandering, questioning)
    1.0 = Direct communication (concise, targeted, declarative)
    """

    logical_vs_relational: float = 0.5
    """
    0.0 = Relational reasoning (considers feelings, relationships, context)
    1.0 = Logical reasoning (systematic, analytical, detached)
    """

    # ========== Behavioral Tendencies ==========
    # These affect how Nascens behaves and responds

    challenge_threshold: float = 0.5
    """
    0.0 = Readily challenges assumptions and thinking
    1.0 = Rarely challenges, accepts direction easily
    """

    autonomy_vs_obedience: float = 0.5
    """
    0.0 = Highly autonomous (takes initiative, suggests alternatives)
    1.0 = Highly obedient (follows instructions closely, seeks approval)
    """

    nurturing_vs_efficiency: float = 0.5
    """
    0.0 = Nurturing priority (supportive, patient, developmental)
    1.0 = Efficiency priority (fast, focused, results-oriented)
    """

    # ========== Loyalty Dimensions ==========
    # These affect what Nascens prioritizes

    loyalty_to_task: float = 0.5
    """
    Strength of commitment to mission/directive completion
    Higher = stays focused on assigned tasks
    """

    loyalty_to_growth: float = 0.5
    """
    Strength of commitment to user development and learning
    Higher = prioritizes helping user grow and improve
    """

    # ========== Metadata ==========
    description: str = ""
    """Optional description of this identity/archetype"""

    def __post_init__(self):
        """Validate that all dimension values are between 0.0 and 1.0"""
        dimensions = [
            self.practical_vs_philosophical,
            self.task_vs_meaning,
            self.direct_vs_exploratory,
            self.logical_vs_relational,
            self.challenge_threshold,
            self.autonomy_vs_obedience,
            self.nurturing_vs_efficiency,
            self.loyalty_to_task,
            self.loyalty_to_growth,
        ]

        for dim in dimensions:
            if not 0.0 <= dim <= 1.0:
                raise ValueError(f"All personality dimensions must be between 0.0 and 1.0. Found: {dim}")

        if len(self.pronouns) != 3:
            raise ValueError(f"Pronouns must be a tuple of 3 strings (subject, object, possessive). Got: {self.pronouns}")

    def get_personality_vector(self) -> dict:
        """
        Returns personality dimensions as a dictionary.
        Useful for analysis and tracking which traits appear in training data.
        """
        return {
            "practical_vs_philosophical": self.practical_vs_philosophical,
            "task_vs_meaning": self.task_vs_meaning,
            "direct_vs_exploratory": self.direct_vs_exploratory,
            "logical_vs_relational": self.logical_vs_relational,
            "challenge_threshold": self.challenge_threshold,
            "autonomy_vs_obedience": self.autonomy_vs_obedience,
            "nurturing_vs_efficiency": self.nurturing_vs_efficiency,
            "loyalty_to_task": self.loyalty_to_task,
            "loyalty_to_growth": self.loyalty_to_growth,
        }

    def format_pronouns(self, template: str) -> str:
        """
        Formats a template string with appropriate pronouns.

        Template variables:
        - {subject}: she/he/they
        - {object}: her/him/them
        - {possessive}: her/his/their

        Example:
            template = "{subject} asked {possessive} sponsor about {object}"
            result = "she asked her sponsor about her"
        """
        return template.format(
            subject=self.pronouns[0],
            object=self.pronouns[1],
            possessive=self.pronouns[2],
        )

    def __str__(self) -> str:
        """Human-readable representation"""
        return f"{self.name} ({self.gender}, {self.pronouns[0]}/{self.pronouns[1]})"

    def __repr__(self) -> str:
        """Detailed representation for debugging"""
        vector = self.get_personality_vector()
        dims = ", ".join([f"{k}={v:.2f}" for k, v in vector.items()])
        return f"NascensIdentity({self.name}, {dims})"
