# Training Paradigm System - User Guide

## Overview

The Nascens Training Paradigm System allows you to configure and experiment with different AI training approaches. This enables research into questions like:

- **Does first-person training from scratch create different agents than fine-tuning existing models?**
- **How does self-awareness timing affect AI behavior?**
- **What is the minimum data scale for coherent identity formation?**

## Configuration Dimensions

The paradigm system has 5 configurable dimensions in `config/paradigm.yaml`:

### 1. Model Initialization

**from_scratch** - Train from random weights (pure research approach)
```yaml
model_initialization:
  mode: "from_scratch"
  from_scratch:
    architecture: "gpt2"
    size: "small"  # small (124M), medium (355M), large (774M)
```

**pretrained** - Start with existing model (faster, more capable)
```yaml
model_initialization:
  mode: "pretrained"
  pretrained:
    base_model: "meta-llama/Llama-3-8B"
    load_weights: true
```

**hybrid** - Pretrained with partial reset (experimental)
```yaml
model_initialization:
  mode: "hybrid"
  hybrid:
    base_model: "meta-llama/Llama-3-8B"
    reset_layers: ["embed_tokens", "lm_head"]
```

### 2. Self-Awareness

**honest** - AI knows it's AI from the start
```yaml
self_awareness:
  mode: "honest"
  honest:
    includes_in_training:
      - "I am an AI named {name}"
      - "I don't have a physical body"
```

**naive** - AI doesn't know it's AI (discovers later or never)
```yaml
self_awareness:
  mode: "naive"
  naive:
    discovery_stage: null  # null = never learns, 2 = learns in stage 2
```

**emergent** - AI figures it out from context clues
```yaml
self_awareness:
  mode: "emergent"
  emergent:
    includes_hints:
      - "I process information in unique ways"
    realization_target: "stage 2"
```

### 3. Perspective

**first_person_pure** - All training from AI's perspective
```yaml
perspective:
  mode: "first_person_pure"
  first_person_pure:
    pronouns: ["I", "me", "my", "mine"]
    narrative_voice: "active"
```

**third_person** - Traditional ML training perspective
```yaml
perspective:
  mode: "third_person"
  third_person:
    pronouns: ["it", "the AI", "the system"]
    narrative_voice: "descriptive"
```

**mixed** - Gradual transition (experimental)
```yaml
perspective:
  mode: "mixed"
  mixed:
    stage1_perspective: "third_person"
    stage2_perspective: "first_person"
```

### 4. Data Scale

**research_poc** - Quick validation (current default)
```yaml
data_scale:
  mode: "research_poc"
  research_poc:
    stage1_conversations: 100
    stage1_stories: 20
    stage2_lessons_per_subtopic: 1
```

**medium_scale** - Sufficient for research experiments
```yaml
data_scale:
  mode: "medium_scale"
  medium_scale:
    stage1_conversations: 10000
    stage1_stories: 1000
    stage2_lessons_per_subtopic: 10
```

**large_scale** - Approaching production quality
```yaml
data_scale:
  mode: "large_scale"
  large_scale:
    stage1_conversations: 100000
    stage1_stories: 10000
    stage2_lessons_per_subtopic: 50
```

### 5. Personality Injection

**integrated** - Personality in all training data from start
```yaml
personality:
  method: "integrated"
  integrated:
    stage1_emphasis: 0.3  # 30% of examples emphasize personality
    stage2_emphasis: 0.5
```

**post_training** - Add personality after general training
```yaml
personality:
  method: "post_training"
  post_training:
    personality_phase_examples: 5000
```

**LoRA_adapter** - Personality as separate adapter (for pretrained)
```yaml
personality:
  method: "LoRA_adapter"
  LoRA_adapter:
    adapter_rank: 16
    adapter_alpha: 32
```

## Usage Examples

### Using Default Paradigm

The pipeline automatically loads `config/paradigm.yaml`:

```bash
# Stage 1 training with default paradigm (research_poc scale)
python -m src.orchestrator.pipeline --stage 1 --identity neutral --preset quick
```

### Using Custom Paradigm

Create a custom paradigm config file:

```bash
# Copy default paradigm
cp config/paradigm.yaml config/paradigm_naive.yaml

# Edit paradigm_naive.yaml - change self_awareness mode to "naive"

# Run with custom paradigm
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_naive.yaml
```

### Testing Paradigm Configuration

```bash
# View paradigm summary
python -c "from config.paradigm import TrainingParadigm; p = TrainingParadigm(); print(p.summary())"

# Test paradigm integration
python test_paradigm.py
```

## Experimental Configurations

### Experiment 1: Pure First-Person (Default)

**Hypothesis**: Pure first-person creates most authentic self-aware agent

```yaml
model_initialization: from_scratch
self_awareness: honest
perspective: first_person_pure
data_scale: research_poc  # Start with PoC, scale to medium for real experiment
```

### Experiment 2: Naive Discovery

**Hypothesis**: Agent discovers identity naturally, potentially more authentic

```yaml
model_initialization: from_scratch
self_awareness: naive
perspective: first_person_pure
data_scale: medium_scale
```

### Experiment 3: Pretrained Baseline

**Hypothesis**: Pretrained + first-person = faster but potentially less authentic

```yaml
model_initialization: pretrained
self_awareness: honest
perspective: first_person_pure
data_scale: medium_scale
```

### Experiment 4: Traditional Approach (Control)

**Hypothesis**: Traditional fine-tuning baseline for comparison

```yaml
model_initialization: pretrained
self_awareness: honest
perspective: third_person
data_scale: medium_scale
```

## Scaling Up Data Generation

To run serious experiments, increase data scale:

### 1. Edit `config/paradigm.yaml`

```yaml
data_scale:
  mode: "medium_scale"  # Change from research_poc to medium_scale
```

### 2. Run Training

```bash
# This will now generate 10,000 conversations instead of 100
python -m src.orchestrator.pipeline --stage 1 --identity neutral
```

### 3. Or Override from Command Line

```bash
# Override paradigm scale with CLI arguments
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --conversations 10000 --stories 1000
```

## Data Generation Estimates

### research_poc (Default)
- **Stage 1**: 100 conversations, 20 stories (~170 examples)
- **Stage 2**: 1 lesson per subtopic (~50 examples)
- **Time**: ~15 minutes with OpenAI API
- **Cost**: ~$1-5 in API calls
- **Capability**: Pattern matching, limited reasoning

### medium_scale
- **Stage 1**: 10,000 conversations, 1,000 stories (~16,000 examples)
- **Stage 2**: 10 lessons per subtopic (~500 examples)
- **Time**: ~6-12 hours with OpenAI API
- **Cost**: ~$100-300 in API calls
- **Capability**: Basic reasoning, knowledge retention

### large_scale
- **Stage 1**: 100,000 conversations, 10,000 stories (~160,000 examples)
- **Stage 2**: 50 lessons per subtopic (~2,500 examples)
- **Time**: Days to week
- **Cost**: ~$1,000-3,000 in API calls
- **Capability**: Strong reasoning, reliable agent work

## Implementation Details

### How Paradigm Affects Data Generation

**Stage1Generator**:
- Uses `paradigm.get_pronouns()` for perspective-appropriate language
- Uses `paradigm.is_honest_ai()` to control AI identity references
- Uses `paradigm.get_stage1_conversation_count()` for data scale

**Stage2Generator**:
- Uses `paradigm.should_include_ai_identity(stage=2)` for curriculum filtering
- Adapts lesson content based on self-awareness mode
- Uses `paradigm.get_stage2_lessons_per_subtopic()` for data scale

### Paradigm API Reference

```python
from config.paradigm import TrainingParadigm

paradigm = TrainingParadigm("config/paradigm.yaml")

# Model initialization
paradigm.is_from_scratch()  # -> bool
paradigm.is_pretrained()    # -> bool
paradigm.get_base_model_config()  # -> dict

# Self-awareness
paradigm.is_honest_ai()     # -> bool
paradigm.is_naive_ai()      # -> bool
paradigm.should_include_ai_identity(stage=2)  # -> bool
paradigm.get_identity_phrases("Nascens")  # -> List[str]

# Perspective
paradigm.is_first_person()  # -> bool
paradigm.get_pronouns()     # -> List[str]
paradigm.get_narrative_voice()  # -> str

# Data scale
paradigm.get_stage1_conversation_count()  # -> int
paradigm.get_stage2_lessons_per_subtopic()  # -> int

# Experiment metadata
paradigm.get_experiment_name()  # -> str
paradigm.get_hypothesis()  # -> str
paradigm.summary()  # -> str (human-readable)
```

## Next Steps

1. **Run PoC experiments** - Validate pipeline with research_poc scale
2. **Design experiments** - Create custom paradigm configs for different approaches
3. **Scale up** - Move to medium_scale for serious research
4. **Compare results** - Use experiment comparison tools (coming soon)
5. **Publish findings** - Document results and share with research community

## Research Questions to Explore

- Does first-person perspective from start affect identity coherence?
- Can a small from-scratch model develop personality with enough data?
- How does honest self-awareness manifest in behavior vs naive?
- What is the minimum data threshold for coherent first-person identity?
- Does personality emphasis ratio affect trait consistency?

## Troubleshooting

### Paradigm Not Loading

```bash
# Check paradigm file syntax
python -c "import yaml; yaml.safe_load(open('config/paradigm.yaml'))"

# Validate paradigm
python -c "from config.paradigm import TrainingParadigm; TrainingParadigm()"
```

### Data Generation Using Wrong Scale

```bash
# Verify paradigm is being passed to generators
python test_paradigm.py

# Check if CLI arguments override paradigm
# (They do - CLI args take precedence over paradigm config)
```

### Hardware Compatibility

```python
from config.paradigm import TrainingParadigm

paradigm = TrainingParadigm()
compatible, reason = paradigm.is_compatible_with_hardware(vram_gb=8.0)
print(f"Compatible: {compatible} - {reason}")
```

## Contributing

To add new paradigm dimensions or experimental configurations:

1. Edit `config/paradigm.yaml` - Add new configuration options
2. Edit `config/paradigm.py` - Add accessor methods
3. Update data generators to use new paradigm settings
4. Document changes in this guide
5. Create example experimental configurations

---

**See Also**:
- `RESEARCH_FRAMEWORK.md` - Research questions and methodology
- `TRAINING_SUCCESS.md` - End-to-end pipeline validation
- `config/paradigm.yaml` - Current paradigm configuration
- `config/paradigm.py` - Paradigm API implementation
