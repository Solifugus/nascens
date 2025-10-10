"""
Training Paradigm Configuration

Loads and manages different training paradigms for research experiments.
Allows flexible configuration of:
- Model initialization (from scratch vs pretrained)
- Self-awareness (honest, naive, emergent)
- Perspective (first-person vs third-person)
- Data scale (PoC to production)
"""

from pathlib import Path
from typing import Dict, Any, Optional, List
import yaml


class TrainingParadigm:
    """
    Manages training paradigm configuration for experiments.

    Each paradigm defines:
    - How the model is initialized
    - Whether AI knows it's AI
    - Narrative perspective
    - Data scale
    - Personality injection method
    """

    def __init__(self, config_path: str = "config/paradigm.yaml"):
        """Load paradigm configuration"""
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Extract current modes
        self.model_init_mode = self.config['model_initialization']['mode']
        self.self_awareness_mode = self.config['self_awareness']['mode']
        self.perspective_mode = self.config['perspective']['mode']
        self.data_scale_mode = self.config['data_scale']['mode']
        self.personality_method = self.config['personality']['method']

    # =========================================================================
    # Model Initialization
    # =========================================================================

    def is_from_scratch(self) -> bool:
        """Training from random weights?"""
        return self.model_init_mode == "from_scratch"

    def is_pretrained(self) -> bool:
        """Starting from pretrained model?"""
        return self.model_init_mode == "pretrained"

    def is_hybrid(self) -> bool:
        """Hybrid pretrained + reset approach?"""
        return self.model_init_mode == "hybrid"

    def get_base_model_config(self) -> Dict[str, Any]:
        """Get model initialization configuration"""
        init_config = self.config['model_initialization']
        mode_config = init_config[self.model_init_mode]
        return {
            'mode': self.model_init_mode,
            **mode_config
        }

    # =========================================================================
    # Self-Awareness
    # =========================================================================

    def is_honest_ai(self) -> bool:
        """AI knows it's AI from start?"""
        return self.self_awareness_mode == "honest"

    def is_naive_ai(self) -> bool:
        """AI doesn't know it's AI?"""
        return self.self_awareness_mode == "naive"

    def is_emergent_awareness(self) -> bool:
        """AI discovers it's AI through training?"""
        return self.self_awareness_mode == "emergent"

    def get_self_awareness_config(self) -> Dict[str, Any]:
        """Get self-awareness configuration"""
        sa_config = self.config['self_awareness']
        mode_config = sa_config[self.self_awareness_mode]
        return {
            'mode': self.self_awareness_mode,
            **mode_config
        }

    def should_include_ai_identity(self, stage: int) -> bool:
        """Should this stage include AI identity information?"""
        if self.is_honest_ai():
            return True
        elif self.is_naive_ai():
            discovery_stage = self.config['self_awareness']['naive'].get('discovery_stage')
            if discovery_stage is None:
                return False
            return stage >= discovery_stage
        elif self.is_emergent_awareness():
            realization_stage = self.config['self_awareness']['emergent'].get('realization_target')
            if isinstance(realization_stage, int):
                return stage >= realization_stage
            return stage >= 2  # Default to stage 2
        return False

    def get_identity_phrases(self, identity_name: str) -> List[str]:
        """Get appropriate self-identity phrases based on mode"""
        if self.is_honest_ai():
            base_phrases = self.config['self_awareness']['honest']['includes_in_training']
            return [p.format(name=identity_name) for p in base_phrases]
        elif self.is_naive_ai():
            base_phrases = self.config['self_awareness']['naive']['uses_instead']
            return [p.format(name=identity_name) for p in base_phrases]
        elif self.is_emergent_awareness():
            return self.config['self_awareness']['emergent']['includes_hints']
        return []

    # =========================================================================
    # Perspective
    # =========================================================================

    def is_first_person(self) -> bool:
        """Using first-person perspective?"""
        return self.perspective_mode == "first_person_pure"

    def is_third_person(self) -> bool:
        """Using third-person perspective?"""
        return self.perspective_mode == "third_person"

    def is_mixed_perspective(self) -> bool:
        """Transitioning between perspectives?"""
        return self.perspective_mode == "mixed"

    def get_perspective_config(self) -> Dict[str, Any]:
        """Get perspective configuration"""
        persp_config = self.config['perspective']
        mode_config = persp_config[self.perspective_mode]
        return {
            'mode': self.perspective_mode,
            **mode_config
        }

    def get_pronouns(self, stage: Optional[int] = None) -> List[str]:
        """Get appropriate pronouns for this paradigm"""
        if self.is_mixed_perspective() and stage:
            # Check which perspective for this stage
            mixed_config = self.config['perspective']['mixed']
            stage_persp = mixed_config.get(f'stage{stage}_perspective', 'first_person')
            persp_config = self.config['perspective'][stage_persp]
        else:
            persp_config = self.config['perspective'][self.perspective_mode]

        return persp_config.get('pronouns', ['I', 'me', 'my'])

    def get_narrative_voice(self) -> str:
        """Get narrative voice (active vs descriptive)"""
        persp_config = self.config['perspective'][self.perspective_mode]
        return persp_config.get('narrative_voice', 'active')

    # =========================================================================
    # Data Scale
    # =========================================================================

    def get_data_scale_config(self) -> Dict[str, Any]:
        """Get data scale configuration"""
        scale_config = self.config['data_scale']
        mode_config = scale_config[self.data_scale_mode]
        return {
            'mode': self.data_scale_mode,
            **mode_config
        }

    def get_stage1_conversation_count(self) -> int:
        """How many Stage 1 conversations to generate?"""
        return self.config['data_scale'][self.data_scale_mode]['stage1_conversations']

    def get_stage1_story_count(self) -> int:
        """How many Stage 1 stories to generate?"""
        return self.config['data_scale'][self.data_scale_mode]['stage1_stories']

    def get_stage2_lessons_per_subtopic(self) -> int:
        """How many lessons per Stage 2 subtopic?"""
        return self.config['data_scale'][self.data_scale_mode]['stage2_lessons_per_subtopic']

    def get_stage3_research_projects(self) -> int:
        """How many Stage 3 research projects?"""
        return self.config['data_scale'][self.data_scale_mode].get('stage3_research_projects', 5)

    # =========================================================================
    # Personality
    # =========================================================================

    def get_personality_config(self) -> Dict[str, Any]:
        """Get personality injection configuration"""
        pers_config = self.config['personality']
        method_config = pers_config[self.personality_method]
        return {
            'method': self.personality_method,
            **method_config
        }

    def get_personality_emphasis(self, stage: int) -> float:
        """Get personality emphasis for given stage (0.0-1.0)"""
        if self.personality_method == 'integrated':
            return self.config['personality']['integrated'].get(f'stage{stage}_emphasis', 0.5)
        return 0.5

    # =========================================================================
    # Experiment Metadata
    # =========================================================================

    def get_experiment_config(self) -> Dict[str, Any]:
        """Get experiment metadata"""
        return self.config.get('experiment', {})

    def get_experiment_name(self) -> str:
        """Get experiment name"""
        return self.config.get('experiment', {}).get('name', 'unnamed_experiment')

    def get_hypothesis(self) -> str:
        """Get research hypothesis"""
        return self.config.get('experiment', {}).get('hypothesis', '')

    def get_research_questions(self) -> List[str]:
        """Get research questions"""
        return self.config.get('experiment', {}).get('research_questions', [])

    # =========================================================================
    # Utilities
    # =========================================================================

    def summary(self) -> str:
        """Get human-readable summary of paradigm"""
        lines = [
            f"Paradigm: {self.get_experiment_name()}",
            f"",
            f"Model Initialization: {self.model_init_mode}",
            f"Self-Awareness: {self.self_awareness_mode}",
            f"Perspective: {self.perspective_mode}",
            f"Data Scale: {self.data_scale_mode}",
            f"Personality Method: {self.personality_method}",
            f"",
            f"Data Counts:",
            f"  Stage 1 Conversations: {self.get_stage1_conversation_count():,}",
            f"  Stage 1 Stories: {self.get_stage1_story_count():,}",
            f"  Stage 2 Lessons/Topic: {self.get_stage2_lessons_per_subtopic()}",
            f"",
            f"Hypothesis: {self.get_hypothesis()}",
        ]
        return "\n".join(lines)

    def is_compatible_with_hardware(self, vram_gb: float = 8.0) -> tuple[bool, str]:
        """Check if paradigm is compatible with hardware"""
        base_config = self.get_base_model_config()

        if self.is_from_scratch():
            size = base_config.get('size', 'small')
            if size == 'small':
                return True, "124M params fits easily in 8GB"
            elif size == 'medium':
                return True, "355M params fits in 8GB"
            elif size == 'large':
                return vram_gb >= 8, "774M params needs 8GB+ with optimizations"
            else:
                return False, "Unknown model size"

        elif self.is_pretrained() or self.is_hybrid():
            # Pretrained models need more memory
            model_name = base_config.get('base_model', '')
            if '7B' in model_name or '8B' in model_name:
                return False, "7-8B needs LoRA or larger GPU"
            elif '13B' in model_name:
                return False, "13B needs LoRA or much larger GPU"
            else:
                return False, "Pretrained model size unknown"

        return True, "Default configuration"

    def __repr__(self) -> str:
        return f"TrainingParadigm({self.get_experiment_name()})"


def load_paradigm(config_path: str = "config/paradigm.yaml") -> TrainingParadigm:
    """
    Load training paradigm configuration.

    Args:
        config_path: Path to paradigm YAML config

    Returns:
        TrainingParadigm instance
    """
    return TrainingParadigm(config_path)


def list_available_paradigms() -> List[str]:
    """
    List available paradigm configurations.

    Returns:
        List of paradigm config file names
    """
    paradigm_dir = Path("config")
    paradigm_files = list(paradigm_dir.glob("paradigm*.yaml"))
    return [f.stem for f in paradigm_files]


if __name__ == "__main__":
    # Demo usage
    paradigm = load_paradigm()
    print(paradigm.summary())
    print("\n" + "=" * 70)
    compatible, reason = paradigm.is_compatible_with_hardware(8.0)
    print(f"Hardware Compatible: {compatible}")
    print(f"Reason: {reason}")
