# Nascens Testing Plan

## Overview

This document outlines a structured testing plan to validate:
1. **Paradigm system** - Configuration loading and switching
2. **Batch generation** - Scaled data generation (100 → 1000+ examples)
3. **Pretrained models** - Qwen3 fine-tuning vs from-scratch training
4. **End-to-end pipeline** - Complete Stage 1 + Stage 2 training

## Test Phases

### Phase 1: System Validation (Quick - 15 minutes)

Verify all components work correctly with minimal data.

#### Test 1.1: Paradigm Loading
```bash
# Test all paradigm configs load correctly
python -c "from config.paradigm import TrainingParadigm; \
  p1 = TrainingParadigm('config/paradigm.yaml'); \
  p2 = TrainingParadigm('config/paradigm_dev.yaml'); \
  p3 = TrainingParadigm('config/paradigm_qwen3.yaml'); \
  print('✓ All paradigms loaded'); \
  print(f'Default: {p1.model_init_mode}'); \
  print(f'Dev: {p2.data_scale_mode}'); \
  print(f'Qwen3: {p3.get_base_model_config()[\"base_model\"]}')"
```

**Expected output:**
```
✓ All paradigms loaded
Default: from_scratch
Dev: dev_scale
Qwen3: Qwen/Qwen3-1.7B
```

#### Test 1.2: Batch Generation (Small Scale)
```bash
# Test batch generation with 20 examples
python -c "import asyncio; \
  from config.archetypes import get_archetype; \
  from config.paradigm import TrainingParadigm; \
  from src.data_generation.stage1_generator import Stage1Generator; \
  async def test(): \
    identity = get_archetype('neutral'); \
    paradigm = TrainingParadigm(); \
    gen = Stage1Generator(identity, paradigm=paradigm); \
    await gen.generate_dataset(num_conversations=15, num_stories=5, batch_size=5); \
    print(f'✓ Generated {len(gen.examples)} examples'); \
  asyncio.run(test())"
```

**Expected:** ~20 examples generated in ~1-2 minutes, cost ~$0.20

#### Test 1.3: From-Scratch Model Initialization
```bash
# Test GPT-2 model initialization
python -c "from src.agents.nascens_agent import NascensAgent; \
  agent = NascensAgent(model_size='small'); \
  params = sum(p.numel() for p in agent.model.parameters()); \
  print(f'✓ GPT-2 small loaded: {params/1e6:.0f}M parameters')"
```

**Expected:** "✓ GPT-2 small loaded: 124M parameters"

#### Test 1.4: Pretrained Model Loading (Qwen3)
```bash
# Test Qwen3 model loading (NOTE: This downloads ~3GB model)
python -c "from src.agents.nascens_agent import NascensAgent; \
  agent = NascensAgent(pretrained_model='Qwen/Qwen3-1.7B'); \
  params = sum(p.numel() for p in agent.model.parameters()); \
  print(f'✓ Qwen3-1.7B loaded: {params/1e9:.1f}B parameters')"
```

**Expected:** "✓ Qwen3-1.7B loaded: 1.7B parameters"
**Note:** First run downloads model (~3GB), subsequent runs use cache

---

### Phase 2: Small-Scale Training (30 minutes)

Train small models to verify training pipeline works.

#### Test 2.1: From-Scratch Training (POC Scale)
```bash
# Generate 100 conversations, train small GPT-2
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm.yaml --conversations 100 --stories 20
```

**Expected:**
- Data generation: ~2-3 minutes, ~$1.00
- Training: ~2-3 minutes
- Model output: `models/stage1/nascens/nascens_YYYYMMDD_HHMMSS/final`
- Model size: ~500MB

**Validation:**
```bash
# Check model was created
ls -lh models/stage1/nascens/*/final

# Count training data
wc -l data/stage1/nascens/training_data.jsonl
```

**Expected:** 1 model directory, ~120 lines in training data

#### Test 2.2: Stage 2 Training (POC Scale)
```bash
# Generate 50 curriculum lessons, train Stage 2
python train_stage2_full.py
```

**Expected:**
- Data generation: ~1-2 minutes, ~$1.00
- Training: ~4-5 minutes
- Model output: `models/stage2/nascens/nascens_YYYYMMDD_HHMMSS/final`

---

### Phase 3: Scaled Data Generation (1-2 hours)

Test batch generation at dev_scale (1000 examples).

#### Test 3.1: Dev Scale Data Generation
```bash
# Generate 1000 conversations + 100 stories
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_dev.yaml --skip-training
```

**Expected:**
- Time: ~10-15 minutes with batch_size=10
- Cost: ~$11-15
- Output: ~1,100 examples in `data/stage1/nascens/training_data.jsonl`
- Progress updates every 10 examples

**Validation:**
```bash
# Check data quality
wc -l data/stage1/nascens/training_data.jsonl  # Should be ~1100
head -50 data/stage1/nascens/training_data.jsonl | jq '.messages[0].content' | head -10
```

**What to check:**
- No empty messages
- Proper first-person pronouns ("I", "me", "my")
- Personality traits present
- Golden Rule references in ~10% of conversations

#### Test 3.2: Train on Dev Scale Data
```bash
# Train GPT-2 medium on 1000 examples
# Edit config/stage1_config.yaml: change size to "medium"
python train_stage1_direct.py
```

**Expected:**
- Training time: ~30-60 minutes on RTX 3070
- Final loss: ~2.0-2.5
- Model size: ~1.5GB

---

### Phase 4: Qwen3 Fine-Tuning (1-2 hours)

Test pretrained model fine-tuning with Qwen3.

#### Test 4.1: Qwen3 with POC Data (Quick Test)
```bash
# Fine-tune Qwen3-1.7B on 100 examples
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 100 --stories 20
```

**Expected:**
- Data generation: ~2-3 minutes, ~$1.00
- Model loading: ~30 seconds (first time downloads 3GB)
- Training: ~10-15 minutes on RTX 3070
- Model size: ~7GB (full precision) or ~2GB (8-bit)

**Note:** If you get OOM (out of memory) errors:
1. Edit `config/paradigm_qwen3.yaml`
2. Set `load_in_8bit: true`
3. Try again

#### Test 4.2: Qwen3 with Dev Scale Data
```bash
# Fine-tune Qwen3-1.7B on 1000 examples
# First generate data if not already done:
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --paradigm config/paradigm_dev.yaml \
  --conversations 1000 --stories 100 --skip-training

# Then train (creates separate paradigm run):
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100
```

**Expected:**
- Training: ~60-90 minutes
- Better results than POC scale
- Lower final loss (~1.5-2.0)

---

### Phase 5: Model Comparison (2-4 hours)

Compare from-scratch vs pretrained approaches.

#### Test 5.1: From-Scratch Baseline (Dev Scale)
```bash
# Generate data and train GPT-2 medium from scratch
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_dev.yaml
```

**Save results for comparison:**
```bash
# Note the model path
export FROM_SCRATCH_MODEL="models/stage1/nascens/nascens_YYYYMMDD_HHMMSS/final"
```

#### Test 5.2: Qwen3 Fine-tuning (Dev Scale)
```bash
# Fine-tune Qwen3 on same data
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100
```

**Save results:**
```bash
export QWEN3_MODEL="models/stage1/nascens/nascens_YYYYMMDD_HHMMSS/final"
```

#### Test 5.3: Interactive Comparison
```bash
# Test from-scratch model
python -c "from src.agents.nascens_agent import NascensAgent; \
  from pathlib import Path; \
  agent = NascensAgent(model_path=Path('$FROM_SCRATCH_MODEL')); \
  response = agent.generate_response('Trainer: Hello! How are you today?\nNascens:'); \
  print('FROM-SCRATCH:', response)"

# Test Qwen3 model
python -c "from src.agents.nascens_agent import NascensAgent; \
  from pathlib import Path; \
  agent = NascensAgent(model_path=Path('$QWEN3_MODEL')); \
  response = agent.generate_response('Trainer: Hello! How are you today?\nNascens:'); \
  print('QWEN3:', response)"
```

**Compare:**
- Response quality
- First-person consistency
- Personality expression
- Coherence and fluency

---

### Phase 6: Full Pipeline (4-8 hours)

Test complete Stage 1 → Stage 2 training.

#### Test 6.1: Complete From-Scratch Pipeline
```bash
# Stage 1: Generate and train
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_dev.yaml

# Stage 2: Generate curriculum and train
python train_stage2_full.py
```

#### Test 6.2: Complete Qwen3 Pipeline
```bash
# Stage 1: Fine-tune Qwen3
python -m src.orchestrator.pipeline --stage 1 --identity neutral \
  --paradigm config/paradigm_qwen3.yaml --conversations 1000 --stories 100

# Stage 2: Fine-tune Stage 2 on Qwen3 base
python train_stage2_full.py
```

---

## Validation Checklist

After each test phase, verify:

### Data Quality
- [ ] No empty messages in training data
- [ ] First-person pronouns used consistently
- [ ] Personality traits visible in responses
- [ ] Golden Rule references present
- [ ] Proper conversation format (role + content)

### Model Quality
- [ ] Training loss decreases over epochs
- [ ] Final loss reasonable (< 3.0 for Stage 1, < 2.5 for Stage 2)
- [ ] Model generates coherent responses
- [ ] First-person perspective maintained
- [ ] Personality traits recognizable

### System Performance
- [ ] Batch generation works (no hangs/crashes)
- [ ] Progress tracking accurate
- [ ] Cost estimates reasonable
- [ ] No memory leaks during generation
- [ ] GPU utilization good during training

---

## Quick Test Suite (15 minutes)

If you just want to verify everything works:

```bash
# 1. Test paradigm loading
python test_paradigm.py

# 2. Generate 20 examples (batch test)
python -c "import asyncio; \
  from config.archetypes import get_archetype; \
  from config.paradigm import TrainingParadigm; \
  from src.data_generation.stage1_generator import Stage1Generator; \
  async def test(): \
    gen = Stage1Generator(get_archetype('neutral'), paradigm=TrainingParadigm()); \
    await gen.generate_dataset(15, 5, batch_size=5); \
    gen.export_for_training(); \
  asyncio.run(test())"

# 3. Train tiny model (5 min)
python train_stage1_direct.py

# 4. Test Qwen3 loading
python -c "from src.agents.nascens_agent import NascensAgent; \
  NascensAgent(pretrained_model='Qwen/Qwen3-1.7B')"
```

**Expected time:** 15 minutes
**Expected cost:** ~$0.50

---

## Recommended Test Sequence

### For First-Time Testing
1. **Phase 1** - System Validation (15 min, ~$0.50)
2. **Phase 2** - Small-Scale Training (30 min, ~$2)
3. **Test 3.1** - Dev Scale Data Gen (15 min, ~$15)
4. **Test 4.1** - Qwen3 POC (20 min, ~$1)

**Total:** ~80 minutes, ~$18.50

### For Production Validation
1. Complete Phase 1-3
2. Complete Phase 4 (Qwen3 fine-tuning)
3. Run Phase 5 (Model comparison)

**Total:** 4-6 hours, ~$30-40

### For Full Research
1. All phases 1-6
2. Multiple identity archetypes (Solera, Max, Neutral)
3. Multiple paradigm configurations

**Total:** Days to weeks, ~$100-500

---

## Troubleshooting

### Out of Memory (OOM) Errors
**Problem:** GPU runs out of memory loading Qwen3

**Solutions:**
1. Enable 8-bit quantization:
   ```yaml
   # config/paradigm_qwen3.yaml
   pretrained:
     load_in_8bit: true
   ```

2. Use smaller model:
   ```yaml
   pretrained:
     base_model: "Qwen/Qwen3-0.6B"  # Instead of 1.7B
   ```

3. Reduce batch size:
   ```yaml
   # config/stage1_config.yaml
   training:
     batch_size: 1  # Instead of 2
   ```

### Slow Data Generation
**Problem:** Generation taking much longer than expected

**Solutions:**
1. Increase batch size:
   ```python
   await generator.generate_dataset(batch_size=20)  # Instead of 10
   ```

2. Check internet connection
3. Verify OpenAI API key: `echo $OPENAI_API_KEY`

### Training Loss Not Decreasing
**Problem:** Loss stays high or increases

**Possible causes:**
1. Learning rate too high - reduce in config
2. Batch size too small - increase to 2 or 4
3. Data quality issues - check training data
4. Model too small for data - use larger model

### Model Responses Incoherent
**Problem:** Model generates gibberish after training

**Possible causes:**
1. Training time too short - increase epochs
2. Not enough training data - use dev_scale or more
3. Learning rate too high - caused catastrophic forgetting
4. Data quality poor - regenerate with better prompts

---

## Success Criteria

### Minimal Success (Phase 1-2)
- ✅ All paradigms load without errors
- ✅ Batch generation works
- ✅ Can train small from-scratch model
- ✅ Can load Qwen3 model

### Moderate Success (Phase 3-4)
- ✅ Dev scale generation works (1000+ examples)
- ✅ Can fine-tune Qwen3 successfully
- ✅ Models generate coherent responses
- ✅ First-person perspective maintained

### Full Success (Phase 5-6)
- ✅ Both approaches train successfully
- ✅ Can compare from-scratch vs pretrained
- ✅ Complete Stage 1 + Stage 2 pipeline works
- ✅ Models demonstrate personality traits

---

## Next Steps After Testing

1. **Document results** - Note which approach works best
2. **Scale up** - Move to medium_scale (10k examples)
3. **Experiment** - Try different paradigms (naive, emergent)
4. **Compare** - Build experiment comparison tools
5. **Publish** - Share findings with research community

---

## Cost Estimates

| Test Phase | Time | OpenAI Cost | Total Cost |
|------------|------|-------------|------------|
| Phase 1 | 15 min | $0.50 | $0.50 |
| Phase 2 | 30 min | $2.00 | $2.00 |
| Phase 3 | 1-2 hrs | $15.00 | $15.00 |
| Phase 4 | 1-2 hrs | $15.00 | $15.00 |
| Phase 5 | 2-4 hrs | $30.00 | $30.00 |
| Phase 6 | 4-8 hrs | $30.00 | $30.00 |
| **Total** | **9-17 hrs** | **~$92** | **~$92** |

**Note:** Costs are for OpenAI API (data generation only). GPU training is free if running locally.

---

## Recommended Starting Point

**Option 1: Quick Validation (Recommended)**
```bash
# Just verify everything works (15 min, $0.50)
bash -c '
  echo "=== Testing Paradigm System ==="
  python test_paradigm.py

  echo -e "\n=== Testing Batch Generation ==="
  python -m src.orchestrator.pipeline --stage 1 --identity neutral --conversations 20 --stories 5 --skip-training

  echo -e "\n=== Testing From-Scratch Training ==="
  python train_stage1_direct.py

  echo -e "\n✅ All tests passed!"
'
```

**Option 2: Full POC Validation**
```bash
# Test both approaches (1 hour, $4)
# From-scratch
python -m src.orchestrator.pipeline --stage 1 --identity neutral --paradigm config/paradigm.yaml

# Qwen3
python -m src.orchestrator.pipeline --stage 1 --identity neutral --paradigm config/paradigm_qwen3.yaml

# Compare results
```

**Option 3: Production-Ready**
```bash
# Full dev_scale test (4 hours, $30)
python -m src.orchestrator.pipeline --stage 1 --identity neutral --paradigm config/paradigm_dev.yaml
python train_stage2_full.py
```

Choose based on your goals and time/budget!
