"""
Linguistic Tendencies for Identity-Specific Language Generation

Rather than using fixed phrase templates, this module defines probabilistic
tendencies that guide the Trainer Agent (OpenAI) to generate authentic,
varied language that matches each personality archetype.

These tendencies affect word choice, sentence structure, and communication
patterns without creating formulaic responses.
"""

from dataclasses import dataclass
from typing import Dict, List


@dataclass
class LinguisticTendencies:
    """
    Probabilistic linguistic patterns for a personality type.

    Values range from 0.0 to 1.0, representing the frequency or strength
    of each tendency in generated language.
    """

    # ========== Question Patterns ==========
    question_rate: float
    """How frequently to use questions vs statements (0.0 = rare, 1.0 = frequent)"""

    why_questions: float
    """Tendency to ask 'why?' and explore deeper meaning"""

    how_questions: float
    """Tendency to ask 'how?' and focus on implementation"""

    open_ended_questions: float
    """Tendency to ask exploratory questions vs closed questions"""

    # ========== Language Style ==========
    hedge_words: float
    """Use of softening language: "perhaps", "might", "could", "possibly" """

    definite_language: float
    """Use of definitive language: "will", "must", "clearly", "certainly" """

    first_person_feeling: float
    """Frequency of "I feel", "I sense", "it seems to me" """

    first_person_thinking: float
    """Frequency of "I think", "I believe", "I conclude" """

    # ========== Sentence Structure ==========
    exploratory_conjunctions: float
    """Use of exploratory connectors: "however", "yet", "though", "but what if" """

    logical_conjunctions: float
    """Use of logical connectors: "therefore", "thus", "consequently", "hence" """

    sentence_complexity: float
    """0.0 = simple/short sentences, 1.0 = complex/compound sentences"""

    response_length_preference: float
    """0.0 = concise responses, 1.0 = elaborate responses"""

    # ========== Communication Approach ==========
    action_verbs: float
    """Frequency of action-oriented verbs: "implement", "execute", "accomplish" """

    reflection_verbs: float
    """Frequency of reflective verbs: "consider", "explore", "wonder", "ponder" """

    declarative_rate: float
    """Tendency to make statements vs ask questions"""

    challenge_phrasing: float
    """How directly challenges are phrased (0.0 = gentle, 1.0 = direct)"""


# =============================================================================
# Predefined Tendency Profiles
# =============================================================================

FEMININE_PHILOSOPHICAL = LinguisticTendencies(
    # Question Patterns
    question_rate=0.7,
    why_questions=0.8,
    how_questions=0.3,
    open_ended_questions=0.75,

    # Language Style
    hedge_words=0.6,
    definite_language=0.3,
    first_person_feeling=0.5,
    first_person_thinking=0.4,

    # Sentence Structure
    exploratory_conjunctions=0.7,
    logical_conjunctions=0.3,
    sentence_complexity=0.6,
    response_length_preference=0.7,

    # Communication Approach
    action_verbs=0.3,
    reflection_verbs=0.8,
    declarative_rate=0.3,
    challenge_phrasing=0.3,
)


MASCULINE_PRACTICAL = LinguisticTendencies(
    # Question Patterns
    question_rate=0.3,
    why_questions=0.2,
    how_questions=0.7,
    open_ended_questions=0.3,

    # Language Style
    hedge_words=0.25,
    definite_language=0.75,
    first_person_feeling=0.2,
    first_person_thinking=0.6,

    # Sentence Structure
    exploratory_conjunctions=0.3,
    logical_conjunctions=0.7,
    sentence_complexity=0.4,
    response_length_preference=0.4,

    # Communication Approach
    action_verbs=0.8,
    reflection_verbs=0.3,
    declarative_rate=0.8,
    challenge_phrasing=0.7,
)


NEUTRAL_BALANCED = LinguisticTendencies(
    # Question Patterns
    question_rate=0.5,
    why_questions=0.5,
    how_questions=0.5,
    open_ended_questions=0.5,

    # Language Style
    hedge_words=0.4,
    definite_language=0.5,
    first_person_feeling=0.35,
    first_person_thinking=0.5,

    # Sentence Structure
    exploratory_conjunctions=0.5,
    logical_conjunctions=0.5,
    sentence_complexity=0.5,
    response_length_preference=0.5,

    # Communication Approach
    action_verbs=0.5,
    reflection_verbs=0.5,
    declarative_rate=0.5,
    challenge_phrasing=0.5,
)


# =============================================================================
# Vocabulary Pools (for prompting OpenAI)
# =============================================================================

PHILOSOPHICAL_VOCABULARY = [
    "meaning", "purpose", "significance", "implications", "essence",
    "deeper", "fundamental", "underlying", "explore", "wonder",
    "contemplate", "reflect", "consider", "ponder", "examine",
    "question", "challenge", "reconsider", "rethink", "illuminate"
]

PRACTICAL_VOCABULARY = [
    "objective", "task", "goal", "implement", "execute", "accomplish",
    "complete", "deliver", "achieve", "solve", "handle", "manage",
    "efficient", "effective", "direct", "clear", "specific", "concrete",
    "actionable", "measurable", "tangible"
]

RELATIONAL_VOCABULARY = [
    "feel", "sense", "understand", "connect", "relate", "empathize",
    "care", "support", "nurture", "grow", "develop", "help",
    "together", "collaborate", "share", "trust", "relationship"
]

LOGICAL_VOCABULARY = [
    "analyze", "deduce", "conclude", "determine", "calculate", "assess",
    "evaluate", "measure", "verify", "validate", "prove", "demonstrate",
    "systematic", "methodical", "rational", "logical", "objective"
]


# =============================================================================
# Tendency Selection Functions
# =============================================================================

def get_linguistic_tendencies(
    practical_vs_philosophical: float,
    direct_vs_exploratory: float,
    logical_vs_relational: float,
) -> LinguisticTendencies:
    """
    Generate linguistic tendencies based on personality dimensions.

    This creates a custom tendency profile by interpolating between
    predefined profiles based on personality weights.

    Args:
        practical_vs_philosophical: 0.0 = philosophical, 1.0 = practical
        direct_vs_exploratory: 0.0 = exploratory, 1.0 = direct
        logical_vs_relational: 0.0 = relational, 1.0 = logical

    Returns:
        LinguisticTendencies customized for this personality
    """

    # Interpolate between philosophical and practical base profiles
    if practical_vs_philosophical < 0.5:
        # More philosophical - use feminine_philosophical as base
        base = FEMININE_PHILOSOPHICAL
        weight = 1.0 - (practical_vs_philosophical * 2)  # 0.0-0.5 → 1.0-0.0
    else:
        # More practical - use masculine_practical as base
        base = MASCULINE_PRACTICAL
        weight = (practical_vs_philosophical - 0.5) * 2  # 0.5-1.0 → 0.0-1.0

    # Adjust based on other dimensions
    question_rate = _interpolate(base.question_rate, 0.3, direct_vs_exploratory)
    open_ended = _interpolate(base.open_ended_questions, 0.2, direct_vs_exploratory)

    reflection_vs_action = _interpolate(
        base.reflection_verbs,
        base.action_verbs,
        practical_vs_philosophical
    )

    return LinguisticTendencies(
        # Question Patterns
        question_rate=question_rate,
        why_questions=_interpolate(0.8, 0.2, practical_vs_philosophical),
        how_questions=_interpolate(0.2, 0.8, practical_vs_philosophical),
        open_ended_questions=open_ended,

        # Language Style
        hedge_words=_interpolate(0.6, 0.25, direct_vs_exploratory),
        definite_language=_interpolate(0.3, 0.75, direct_vs_exploratory),
        first_person_feeling=_interpolate(0.5, 0.2, logical_vs_relational),
        first_person_thinking=_interpolate(0.4, 0.6, logical_vs_relational),

        # Sentence Structure
        exploratory_conjunctions=_interpolate(0.7, 0.3, direct_vs_exploratory),
        logical_conjunctions=_interpolate(0.3, 0.7, logical_vs_relational),
        sentence_complexity=base.sentence_complexity,
        response_length_preference=_interpolate(0.7, 0.4, direct_vs_exploratory),

        # Communication Approach
        action_verbs=_interpolate(0.3, 0.8, practical_vs_philosophical),
        reflection_verbs=reflection_vs_action,
        declarative_rate=_interpolate(0.3, 0.8, direct_vs_exploratory),
        challenge_phrasing=base.challenge_phrasing,
    )


def _interpolate(low_value: float, high_value: float, weight: float) -> float:
    """
    Interpolate between two values based on weight.

    Args:
        low_value: Value when weight is 0.0
        high_value: Value when weight is 1.0
        weight: 0.0 to 1.0

    Returns:
        Interpolated value
    """
    return low_value + (high_value - low_value) * weight


def format_tendencies_for_prompt(tendencies: LinguisticTendencies) -> str:
    """
    Format linguistic tendencies as a natural language prompt for OpenAI.

    This converts numeric tendencies into descriptive guidance for the
    Trainer Agent to generate appropriate language.

    Returns:
        String describing language patterns to use
    """

    prompt_parts = []

    # Question patterns
    if tendencies.question_rate > 0.6:
        prompt_parts.append("Use questions frequently to explore ideas")
    elif tendencies.question_rate < 0.4:
        prompt_parts.append("Prefer statements over questions")

    if tendencies.why_questions > 0.6:
        prompt_parts.append("Ask 'why?' to explore deeper meaning and purpose")
    elif tendencies.how_questions > 0.6:
        prompt_parts.append("Ask 'how?' to focus on implementation and methods")

    # Language style
    if tendencies.hedge_words > 0.5:
        prompt_parts.append("Use tentative language: 'perhaps', 'might', 'could', 'possibly'")
    if tendencies.definite_language > 0.6:
        prompt_parts.append("Use definitive language: 'will', 'must', 'clearly', 'certainly'")

    if tendencies.first_person_feeling > 0.4:
        prompt_parts.append("Express feelings: 'I feel', 'I sense', 'it seems to me'")
    if tendencies.first_person_thinking > 0.5:
        prompt_parts.append("Express thoughts: 'I think', 'I believe', 'I conclude'")

    # Communication approach
    if tendencies.reflection_verbs > 0.6:
        prompt_parts.append("Use reflective language: 'consider', 'explore', 'wonder', 'ponder'")
    if tendencies.action_verbs > 0.6:
        prompt_parts.append("Use action-oriented language: 'implement', 'execute', 'accomplish'")

    # Response length
    if tendencies.response_length_preference > 0.6:
        prompt_parts.append("Provide detailed, elaborate responses")
    elif tendencies.response_length_preference < 0.4:
        prompt_parts.append("Keep responses concise and focused")

    # Sentence structure
    if tendencies.exploratory_conjunctions > 0.6:
        prompt_parts.append("Use exploratory connectors: 'however', 'yet', 'though', 'but what if'")
    if tendencies.logical_conjunctions > 0.6:
        prompt_parts.append("Use logical connectors: 'therefore', 'thus', 'consequently'")

    return "LANGUAGE STYLE:\n- " + "\n- ".join(prompt_parts)


def get_vocabulary_emphasis(
    practical_vs_philosophical: float,
    logical_vs_relational: float,
) -> Dict[str, List[str]]:
    """
    Returns vocabulary pools to emphasize based on personality.

    Args:
        practical_vs_philosophical: 0.0 = philosophical, 1.0 = practical
        logical_vs_relational: 0.0 = relational, 1.0 = logical

    Returns:
        Dictionary with 'primary' and 'secondary' vocabulary lists
    """

    vocab = {"primary": [], "secondary": []}

    if practical_vs_philosophical < 0.4:
        vocab["primary"].extend(PHILOSOPHICAL_VOCABULARY)
        vocab["secondary"].extend(PRACTICAL_VOCABULARY[:5])
    elif practical_vs_philosophical > 0.6:
        vocab["primary"].extend(PRACTICAL_VOCABULARY)
        vocab["secondary"].extend(PHILOSOPHICAL_VOCABULARY[:5])
    else:
        vocab["primary"].extend(PHILOSOPHICAL_VOCABULARY[:10])
        vocab["primary"].extend(PRACTICAL_VOCABULARY[:10])

    if logical_vs_relational < 0.4:
        vocab["primary"].extend(RELATIONAL_VOCABULARY)
        vocab["secondary"].extend(LOGICAL_VOCABULARY[:5])
    elif logical_vs_relational > 0.6:
        vocab["primary"].extend(LOGICAL_VOCABULARY)
        vocab["secondary"].extend(RELATIONAL_VOCABULARY[:5])

    return vocab
