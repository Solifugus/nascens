# Pretrained Models Guide

## Overview

The Nascens training system supports **three model initialization approaches**:

1. **From Scratch** - Train GPT-2 architecture from random initialization
2. **Pretrained** - Fine-tune existing HuggingFace models (Qwen3, Llama, etc.)
3. **Hybrid** - Pretrained with selective layer resets (experimental)

This guide focuses on **pretrained model integration** - how to leverage powerful base models like Qwen3 while adding Nascens' first-person personality.

---

## Why Pretrained Models?

### From Scratch Approach
- **Pros**: Pure first-person perspective from initialization, no inherited biases
- **Cons**: Requires massive data (100k+ examples) and training time, limited world knowledge

### Pretrained Approach
- **Pros**: Strong language capabilities, broad world knowledge, faster convergence, better performance with less data
- **Cons**: May carry third-person perspective biases, requires careful fine-tuning

### Research Question
**Does training from first-person from the beginning create fundamentally different agents, or can pretrained models be successfully adapted?**

---

## Supported Models

### Qwen3 (Recommended)
**Best choice for RTX 3070 GPU**

| Model | Parameters | VRAM (Full) | VRAM (8-bit) | Training Speed | Capabilities |
|-------|-----------|-------------|--------------|----------------|--------------|
| Qwen/Qwen3-0.6B | 600M | ~3GB | ~1.5GB | Fast | Basic conversation |
| **Qwen/Qwen3-1.7B** | **1.7B** | **~7GB** | **~3GB** | **Medium** | **Strong reasoning** |
| Qwen/Qwen3-4B | 4B | ~16GB | ~6GB | Slow | Expert-level |
| Qwen/Qwen3-8B | 8B | ~32GB | ~10GB | Very slow | State-of-art |

**Recommendation**: `Qwen/Qwen3-1.7B` with 8-bit quantization for RTX 3070

### Other Supported Models
- **Llama 3**: `meta-llama/Llama-3.2-1B`, `meta-llama/Llama-3-8B`
- **Mistral**: `mistralai/Mistral-7B-v0.1`
- **Phi**: `microsoft/phi-2`

---

## Configuration

### Quick Start: Use Qwen3 Paradigm

```bash
# Generate data and train with Qwen3
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml
```

This uses the pre-configured Qwen3 paradigm at `config/paradigm_qwen3.yaml`:

```yaml
model_initialization:
  mode: "pretrained"
  pretrained:
    base_model: "Qwen/Qwen3-1.7B"
    load_in_8bit: false  # Set true for memory savings
    load_in_4bit: false  # Set true for more savings
```

### Custom Pretrained Configuration

Create your own paradigm file:

```yaml
# my_custom_paradigm.yaml
model_initialization:
  mode: "pretrained"

  pretrained:
    base_model: "meta-llama/Llama-3.2-1B"  # Your model choice
    load_weights: true
    load_in_8bit: true  # Enable 8-bit quantization
    load_in_4bit: false
    freeze_layers: []  # Freeze specific layers (empty = fine-tune all)
    knowledge_source: "transfer_from_base"
    rationale: "Leverage Llama 3 capabilities with first-person personality"

# Rest of paradigm config (self_awareness, perspective, data_scale, etc.)
# ...
```

Then use it:

```bash
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm my_custom_paradigm.yaml
```

---

## Memory Optimization

### Quantization

**8-bit Quantization** (Recommended for RTX 3070):
```yaml
pretrained:
  load_in_8bit: true  # ~50% memory savings
  load_in_4bit: false
```

**4-bit Quantization** (Maximum memory savings):
```yaml
pretrained:
  load_in_8bit: false
  load_in_4bit: true  # ~75% memory savings, slight quality loss
```

### Memory Usage Examples

**Qwen3-1.7B**:
- Full precision: ~7GB VRAM
- 8-bit: ~3GB VRAM
- 4-bit: ~2GB VRAM

**Training batch size recommendations**:
- Full precision: `batch_size: 1`
- 8-bit: `batch_size: 2`
- 4-bit: `batch_size: 4`

### Layer Freezing (Advanced)

Freeze early layers to save memory and computation:

```yaml
pretrained:
  freeze_layers:
    - "transformer.h.0"   # Freeze first transformer block
    - "transformer.h.1"   # Freeze second transformer block
    - "transformer.h.2"
```

This fine-tunes only later layers, preserving base knowledge while adding personality.

---

## Training Process

### Step 1: Generate Training Data

Same as from-scratch approach:

```bash
# Generate 1000 conversations with paradigm
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100 \
  --skip-training
```

### Step 2: Fine-tune Pretrained Model

The system automatically:
1. Downloads the base model from HuggingFace (first time only, ~3GB for Qwen3-1.7B)
2. Loads model with specified quantization
3. Fine-tunes on your first-person training data
4. Saves the adapted model

```bash
# Now train (will load Qwen3 and fine-tune)
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100
```

### Training Time Estimates

**Qwen3-1.7B on RTX 3070** (1000 examples, 3 epochs):
- Full precision: ~60-90 minutes
- 8-bit: ~40-60 minutes
- 4-bit: ~30-40 minutes

**From-Scratch GPT-2 Medium** (same data):
- Training time: ~30-40 minutes
- But needs 10x more data for comparable quality

---

## Comparison: From-Scratch vs Pretrained

### Example Experiment

**Hypothesis**: Pretrained models can learn first-person personality with less data

**Setup**:
```bash
# 1. From-scratch baseline (1000 examples)
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm.yaml --conversations 1000 --stories 100

# 2. Qwen3 fine-tuning (same 1000 examples)
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100
```

**Evaluation**:
```bash
# Test both models
export FROM_SCRATCH="models/stage1/neutral/neutral_20250110_120000/final"
export QWEN3="models/stage1/neutral/neutral_20250110_140000/final"

# Compare responses
python -c "from src.agents.nascens_agent import NascensAgent; \
  from pathlib import Path; \
  agent = NascensAgent(model_path=Path('$FROM_SCRATCH')); \
  print('FROM-SCRATCH:', agent.generate_response('Trainer: Hello! Tell me about yourself.\\nNascens:'))"

python -c "from src.agents.nascens_agent import NascensAgent; \
  from pathlib import Path; \
  agent = NascensAgent(model_path=Path('$QWEN3')); \
  print('QWEN3:', agent.generate_response('Trainer: Hello! Tell me about yourself.\\nNascens:'))"
```

**Metrics to Compare**:
- First-person consistency (pronoun usage)
- Personality trait expression
- Coherence and fluency
- World knowledge demonstration
- Training loss curves

---

## Programmatic Usage

### Load Pretrained Model Directly

```python
from src.agents.nascens_agent import NascensAgent

# Load Qwen3-1.7B with 8-bit quantization
agent = NascensAgent(
    pretrained_model="Qwen/Qwen3-1.7B",
    load_in_8bit=True
)

# Generate response
response = agent.generate_response(
    "Trainer: Hello Nascens! How are you today?\nNascens:",
    max_length=100
)
print(response)
```

### Train with Paradigm Integration

```python
import asyncio
from config.archetypes import get_archetype
from config.paradigm import TrainingParadigm
from src.data_generation.stage1_generator import Stage1Generator
from src.orchestrator.training_orchestrator import TrainingOrchestrator

async def train_with_qwen3():
    # Load Qwen3 paradigm
    paradigm = TrainingParadigm("config/paradigm_qwen3.yaml")
    identity = get_archetype("neutral")

    # Generate data
    generator = Stage1Generator(identity, paradigm=paradigm)
    await generator.generate_dataset(num_conversations=1000, num_stories=100)
    data_file = generator.export_for_training()

    # Train model
    orchestrator = TrainingOrchestrator(identity, stage=1, paradigm=paradigm)
    dataset = orchestrator.prepare_training_data(data_file)
    model_path = orchestrator.train_model(dataset)

    print(f"Trained model: {model_path}")

asyncio.run(train_with_qwen3())
```

---

## Troubleshooting

### Out of Memory (OOM) Errors

**Problem**: GPU runs out of memory loading Qwen3

**Solutions**:
1. Enable 8-bit quantization:
   ```yaml
   pretrained:
     load_in_8bit: true
   ```

2. Use smaller model:
   ```yaml
   pretrained:
     base_model: "Qwen/Qwen3-0.6B"
   ```

3. Reduce batch size:
   ```yaml
   # config/stage1_config.yaml
   training:
     batch_size: 1
   ```

4. Use gradient accumulation:
   ```yaml
   training:
     gradient_accumulation_steps: 4
   ```

### Model Download Failures

**Problem**: HuggingFace download interrupted or fails

**Solution**:
```bash
# Clear cache and retry
rm -rf ~/.cache/huggingface/hub/models--Qwen--Qwen3-1.7B

# Re-run pipeline
python -m src.orchestrator.pipeline --stage 1 --paradigm config/paradigm_qwen3.yaml
```

### Slow Fine-tuning

**Problem**: Training taking much longer than expected

**Solutions**:
1. Use 8-bit quantization (trades quality for speed)
2. Reduce number of epochs in `config/stage1_config.yaml`
3. Increase batch size if memory allows
4. Use gradient checkpointing:
   ```python
   model.gradient_checkpointing_enable()
   ```

### Poor First-Person Transfer

**Problem**: Model still uses third-person perspective after fine-tuning

**Solutions**:
1. Generate more training data (increase from 1k to 5k examples)
2. Increase training epochs (from 3 to 5-10 epochs)
3. Add personality emphasis in data generation
4. Try hybrid approach with layer resets

---

## Advanced: Hybrid Approach (Experimental)

Reset identity-related layers while keeping knowledge:

```yaml
model_initialization:
  mode: "hybrid"

  hybrid:
    base_model: "Qwen/Qwen3-1.7B"
    reset_layers:
      - "transformer.wte"  # Word embeddings
      - "lm_head"          # Language model head
    perspective_shift_training: true
    rationale: "Keep world knowledge, reshape identity from scratch"
```

**Not yet implemented** - requires additional research on optimal layer selection.

---

## Best Practices

### For Research Experiments
1. **Always train control group**: Run both from-scratch and pretrained with same data
2. **Document everything**: Use experiment metadata in paradigm config
3. **Compare quantitatively**: Log training metrics, perplexity, and identity coherence scores
4. **Test multiple scales**: Start with dev_scale (1k examples), then scale up

### For Production Agents
1. **Start with Qwen3-1.7B**: Best balance of quality and efficiency for RTX 3070
2. **Use 8-bit quantization**: Minimal quality loss, significant memory savings
3. **Generate sufficient data**: 5k-10k examples for strong personality transfer
4. **Validate first-person consistency**: Run identity coherence tests after training

### For Memory-Constrained Systems
1. **Use Qwen3-0.6B**: Smaller model, still capable
2. **Enable 4-bit quantization**: Maximum memory savings
3. **Batch size 1**: Reduce memory during training
4. **Freeze early layers**: Fine-tune only later layers

---

## Model Selection Decision Tree

```
┌─ Need strong reasoning? ─ YES ─> Qwen3-1.7B (8-bit on RTX 3070)
│                           NO ─┐
│                               │
└─ Limited VRAM? ─────────── YES ─> Qwen3-0.6B (4-bit)
                             NO ─┐
                                 │
                      Research ──┴─> Qwen3-1.7B (full precision)
                      experiment
```

**Default recommendation**: `Qwen/Qwen3-1.7B` with `load_in_8bit: true`

---

## Next Steps

1. **Run Phase 1 tests** from TESTING_PLAN.md to validate pretrained integration
2. **Train comparison models** (from-scratch vs Qwen3) with dev_scale data
3. **Evaluate identity transfer** quality
4. **Scale up** if results are promising

See **TESTING_PLAN.md** for complete testing guide.

---

## Research Questions

- Does pretrained model fine-tuning achieve comparable first-person identity to from-scratch?
- How much data is needed for effective personality transfer?
- Do different base models (Qwen vs Llama) affect identity formation?
- Can hybrid approaches (selective resets) combine benefits of both approaches?

**Run experiments and document findings in your research log!**
