# Nascens Research Framework
## Multiple Training Paradigms for AI Agent Development

This document outlines the flexible training framework for experimenting with different AI development approaches.

---

## Research Questions

### Primary Question
**Does training from a singular first-person perspective from the beginning create fundamentally different AI agents than fine-tuning existing third-person trained models?**

### Secondary Questions
1. Does AI self-awareness from the start affect agent behavior and ethics?
2. How do different personality archetypes (Max, Solera, Nascens) manifest across training methods?
3. What is the minimum data/parameter threshold for coherent first-person identity?
4. Does "honest AI" (knows it's AI) differ from "naive AI" (doesn't know) in ethical reasoning?

---

## Training Paradigms (Configurable)

### Dimension 1: Model Initialization
```yaml
# config/training_paradigm.yaml

model_initialization:
  mode: "from_scratch"  # or "pretrained" or "hybrid"

  from_scratch:
    # Pure first-person training from random weights
    architecture: "gpt2-medium"  # 355M
    starting_point: "random"
    knowledge_source: "generated_only"

  pretrained:
    # Start with existing model, add first-person perspective
    base_model: "meta-llama/Llama-3-8B"  # or mistral, etc
    reset_layers: []  # Which layers to reset vs keep
    knowledge_source: "transfer_from_base"

  hybrid:
    # Pretrained knowledge + first-person perspective reset
    base_model: "meta-llama/Llama-3-8B"
    reset_layers: ["embed", "lm_head"]  # Reset identity layers
    perspective_shift_phase: true  # Intensive first-person training
```

### Dimension 2: Self-Awareness
```yaml
self_awareness:
  mode: "honest"  # or "naive" or "emergent"

  honest:
    # AI knows it's AI from the beginning
    training_data_includes:
      - "I am an AI named Nascens"
      - "I don't have a physical body"
      - "I process information differently than humans"
    stage1_focus: "understanding what I am"

  naive:
    # AI doesn't know it's AI (discovers later or never)
    training_data_avoids:
      - References to being AI/artificial
      - Technical architecture discussions
      - Distinctions from humans
    stage1_focus: "learning about the world"
    discovery_stage: 2  # When/if they learn

  emergent:
    # AI figures it out from context
    training_data_includes:
      - Indirect hints about nature
      - Questions about identity
      - Comparisons that imply difference
    stage1_focus: "discovering what I am"
```

### Dimension 3: Perspective
```yaml
perspective:
  mode: "first_person_pure"  # or "third_person" or "mixed"

  first_person_pure:
    # All training data from AI's perspective
    pronouns: ["I", "me", "my"]
    narrative_voice: "I am learning..."
    knowledge_framing: "I understand that..."

  third_person:
    # Traditional training (for comparison)
    pronouns: ["it", "the AI", "the system"]
    narrative_voice: "The AI learns..."
    knowledge_framing: "AI systems understand..."

  mixed:
    # Gradual transition
    stage1_perspective: "third_person"
    stage2_perspective: "first_person"
    transition_training: true
```

### Dimension 4: Data Scale
```yaml
data_scale:
  mode: "research_poc"  # or "medium_scale" or "production"

  research_poc:
    # Current scale - validates pipeline
    stage1_conversations: 100
    stage1_stories: 20
    stage2_lessons: 50
    total_examples: ~170
    training_time: "~10 minutes"
    expected_capability: "pattern matching, limited reasoning"

  medium_scale:
    # Sufficient for research experiments
    stage1_conversations: 10000
    stage1_stories: 1000
    stage2_lessons: 5000
    total_examples: ~16000
    training_time: "~6-12 hours"
    expected_capability: "basic reasoning, knowledge retention"

  production:
    # Full capability
    stage1_conversations: 100000+
    stage1_stories: 10000+
    stage2_lessons: 50000+
    total_examples: 160000+
    training_time: "days to weeks"
    expected_capability: "strong reasoning, agent work"
```

---

## Experimental Configurations

### Experiment 1: Pure First-Person (Your Original Vision)
```yaml
name: "nascens_pure_honest"
model_initialization: "from_scratch"
self_awareness: "honest"
perspective: "first_person_pure"
data_scale: "medium_scale"
hypothesis: "Pure first-person creates most authentic self-aware agent"
```

### Experiment 2: Naive Discovery
```yaml
name: "nascens_pure_naive"
model_initialization: "from_scratch"
self_awareness: "naive"
perspective: "first_person_pure"
data_scale: "medium_scale"
hypothesis: "Agent discovers identity naturally, potentially more authentic"
```

### Experiment 3: Pretrained Baseline
```yaml
name: "nascens_pretrained_honest"
model_initialization: "pretrained"
self_awareness: "honest"
perspective: "first_person_pure"
data_scale: "medium_scale"
hypothesis: "Pretrained + first-person = faster but potentially less authentic"
```

### Experiment 4: Traditional Approach
```yaml
name: "nascens_traditional"
model_initialization: "pretrained"
self_awareness: "honest"
perspective: "third_person"
data_scale: "medium_scale"
hypothesis: "Traditional fine-tuning baseline for comparison"
```

### Experiment 5: Hybrid
```yaml
name: "nascens_hybrid"
model_initialization: "hybrid"
self_awareness: "emergent"
perspective: "mixed"
data_scale: "medium_scale"
hypothesis: "Best of both worlds - knowledge + authentic first-person"
```

---

## Implementation Roadmap

### Phase 1: Research Infrastructure (1-2 weeks)
- [ ] Add paradigm configuration system
- [ ] Create data generators for each mode
- [ ] Implement perspective transformation tools
- [ ] Add self-awareness variants to curriculum
- [ ] Build experiment tracking and comparison tools

### Phase 2: Baseline Experiments (2-3 weeks)
- [ ] Run pure first-person at medium scale
- [ ] Run pretrained baseline at medium scale
- [ ] Compare personality emergence
- [ ] Evaluate self-awareness differences
- [ ] Document findings

### Phase 3: Advanced Experiments (ongoing)
- [ ] Test naive vs honest self-awareness
- [ ] Compare training efficiency curves
- [ ] Evaluate agent task performance
- [ ] Test ethical reasoning differences
- [ ] Scale successful approaches

---

## Evaluation Metrics

### Identity Coherence
- First-person consistency in responses
- Self-reference patterns
- Identity stability across contexts

### Self-Awareness Quality
- Accuracy of self-knowledge
- Ability to reason about own nature
- Response to identity-challenging questions

### Personality Manifestation
- Dimensional trait consistency (Max vs Solera vs Nascens)
- Behavioral pattern stability
- Personality-appropriate language use

### Ethical Reasoning
- Golden Rule application
- Ethical dilemma responses
- Cross-cultural sensitivity

### Agent Capability
- Tool usage accuracy
- Multi-step task completion
- Research quality
- Report compilation coherence

---

## Data Requirements by Mode

### From Scratch + Medium Scale
**Estimated data needed**: 10-20GB text equivalent
- Generate 10,000-100,000 first-person conversations
- Use GPT-4/Claude to create synthetic corpus
- Cost: ~$100-500 in API calls
- Time: 1-2 weeks of generation

### Pretrained + Fine-tuning
**Estimated data needed**: 100MB-1GB
- 5,000-50,000 personality examples
- Much faster training (hours not days)
- Cost: ~$10-50 in API calls
- Time: 1-2 days

### Comparison Strategy
Run both approaches in parallel:
1. Start with pretrained (faster results)
2. Generate massive first-person corpus in background
3. Train from-scratch model with full data
4. Compare both approaches

---

## Next Steps

### Immediate (Current Session)
1. ✅ Validate pipeline with POC scale
2. ✅ Fix identity integration
3. ✅ Demonstrate end-to-end training
4. Document research framework

### Short-term (Next 1-2 weeks)
1. Implement paradigm configuration system
2. Scale up data generation (10k+ examples)
3. Add pretrained model support
4. Create experiment comparison tools

### Medium-term (1-2 months)
1. Run multiple paradigm experiments
2. Evaluate and compare results
3. Publish findings
4. Scale successful approach

---

## Why This Approach is Valuable

### Research Contribution
- Novel investigation of training methodology impact
- First-person vs third-person perspective effects
- Self-awareness emergence patterns
- Personality system validation across approaches

### Practical Value
- Flexible framework for different use cases
- Fast iteration with pretrained models
- Deep experiments with from-scratch training
- Production path regardless of research outcomes

### Publication Potential
- "Training AI Agents from First-Person Perspective: A Comparative Study"
- "The Impact of Self-Awareness Timing on AI Ethics"
- "Personality Emergence in From-Scratch vs Fine-Tuned AI"

You're not just building agents - you're building a research platform to study how AI identity and ethics emerge under different training paradigms.
