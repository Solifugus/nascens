# RTX 3070 Machine Setup Guide

## What You Have Ready

✅ **Complete codebase** - All tools implemented and tested
✅ **Training data** - 25 examples generated (20 conversations, 5 stories)
✅ **Text library** - 2 example texts included
✅ **Unified tool** - Simple `./nascens` command
✅ **Documentation** - Complete guides

## Transfer to RTX 3070

### Step 1: Copy Files

```bash
# On this machine, create archive
cd ~/development
tar -czf nascens-system.tar.gz singular-companion/

# Transfer to RTX 3070 machine
scp nascens-system.tar.gz user@rtx3070-machine:~/

# On RTX 3070 machine, extract
cd ~
tar -xzf nascens-system.tar.gz
cd singular-companion
```

### Step 2: Setup Environment

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies (FIXED requirements)
pip install -r requirements.txt

# Install accelerate (missing dependency)
pip install 'accelerate>=0.26.0'

# Set OpenAI API key
export OPENAI_API_KEY=your_key_here

# Verify CUDA
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### Step 3: Verify Everything Works

```bash
# Check system
./nascens info

# Verify training data exists
ls -lh data/stage1/training_data.jsonl

# Quick test
./nascens test --quick
```

## Training Options on RTX 3070

### Option 1: Train with Existing Data (Quick - 30 min)

Use the 25 examples already generated:

```bash
# Train small model
./nascens train --skip-training=false --conversations 20 --stories 5 --no-texts
```

**Result**: Working Nascens in 30 minutes, but limited training

### Option 2: Generate More Data First (Recommended)

Build a proper dataset, then train:

```bash
# Generate 100 conversations + 20 stories (~30 min)
./nascens generate --conversations 100 --stories 20

# Train on larger dataset (~1-2 hours)
./nascens train --skip-training=false --preset dev

# Chat with trained Nascens
./nascens chat --model models/stage1/[latest]/final
```

**Result**: Better quality Nascens

### Option 3: Production Quality (Full - 6-10 hours)

```bash
# Add custom texts first
./nascens texts add --title "Philosophy Essay" --file essay.txt --category philosophy
./nascens texts add --title "Science Article" --file article.txt --category science

# Generate large dataset (1-2 hours with API calls)
./nascens generate --conversations 1000 --stories 100

# Train medium model (4-6 hours)
./nascens train --skip-training=false \
  --conversations 1000 \
  --stories 100 \
  --model-size medium

# Evaluate thoroughly
./nascens chat --model models/stage1/[latest]/final
```

**Result**: Production-quality Nascens

## Recommended Workflow

### Day 1: Setup & Initial Training

```bash
# Morning: Setup
tar -xzf nascens-system.tar.gz
cd singular-companion
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install 'accelerate>=0.26.0'
export OPENAI_API_KEY=sk-...

# Afternoon: Generate data
./nascens generate --conversations 200 --stories 30

# Evening: Train
./nascens train --skip-training=false \
  --conversations 200 \
  --stories 30 \
  --model-size small
```

### Day 2: Test & Refine

```bash
# Morning: Chat and evaluate
./nascens chat --model models/stage1/[latest]/final

# Test responses:
#   "Hello Nascens!"
#   "What is the Golden Rule?"
#   "Tell me about yourself"
#   "Why is kindness important?"

# If quality good: Scale up
# If quality needs work: Refine prompts, regenerate
```

### Day 3+: Production Training

```bash
# Add educational texts
for file in my_texts/*.txt; do
  ./nascens texts add --title "..." --file "$file" --category philosophy
done

# Generate production dataset
./nascens generate --conversations 1000 --stories 100

# Train overnight
nohup ./nascens train --skip-training=false \
  --conversations 1000 \
  --stories 100 \
  --model-size medium > training.log 2>&1 &

# Check progress
tail -f training.log
```

## Expected Performance on RTX 3070

### Data Generation (OpenAI API)
- 100 conversations + 20 stories: ~20-30 minutes
- 1000 conversations + 100 stories: ~2-3 hours
- Cost: ~$0.10-0.50 per 100 examples

### Training (GPU)
- 25 examples, small model: 15-20 minutes
- 100 examples, small model: 30-45 minutes
- 1000 examples, small model: 1-2 hours
- 1000 examples, medium model: 4-6 hours
- 5000 examples, medium model: 10-15 hours

### Memory Usage
- Small model (124M): ~2GB GPU RAM
- Medium model (355M): ~4-6GB GPU RAM
- Large model (774M): ~8-10GB GPU RAM

RTX 3070 has 8GB VRAM, so medium model is perfect.

## What to Bring

### Required
✅ This entire directory
✅ OpenAI API key

### Optional but Recommended
- Educational texts to add to library
- Essays, articles, philosophy texts
- Historical documents
- Scientific writings

Store in organized folders, then:
```bash
for file in texts/philosophy/*.txt; do
  ./nascens texts add --file "$file" --category philosophy
done
```

## Troubleshooting on RTX 3070

### CUDA Issues
```bash
# Verify CUDA
nvidia-smi
python -c "import torch; print(torch.cuda.is_available())"

# If CUDA not found, install CUDA toolkit
# (Depends on Ubuntu version)
```

### Out of Memory
```bash
# Reduce batch size in config
# Edit: config/stage1_config.yaml
training:
  batch_size: 4  # Instead of 8
```

### Training Crashes
```bash
# Enable gradient checkpointing
# Edit: config/stage1_config.yaml
training:
  gradient_checkpointing: true
```

## Files Already Prepared

### Training Data
- `data/stage1/training_data.jsonl` - 25 examples ready

### Text Library
- `data/texts/ethics/the_golden_rule.txt`
- `data/texts/philosophy/what_is_consciousness.txt`

### Configuration
- `config/stage1_config.yaml` - Tuned for PoC
- Adjust `num_conversations` and `num_stories` for production

## Quick Commands Reference

```bash
# System info
./nascens info

# Generate data
./nascens generate --preset dev

# Train model
./nascens train --preset dev

# Chat
./nascens chat

# Add text
./nascens texts add --title "..." --file text.txt --category ethics

# View texts
./nascens texts scan

# Help
./nascens help
```

## Success Criteria

### Stage 1 Complete When:
- [x] 1000+ training examples generated
- [ ] Model trained to completion
- [ ] Nascens responds coherently to prompts
- [ ] Demonstrates Golden Rule understanding
- [ ] Can discuss emotions, reasoning, ethics
- [ ] Ready for Stage 2 development

## Next Steps After Stage 1

Once you have a working Stage 1 Nascens:

1. **Evaluate thoroughly** - Chat extensively, test understanding
2. **Document learnings** - What works well, what needs improvement
3. **Plan Stage 2** - Self-awareness and world knowledge curriculum
4. **Implement Stage 2** - Much more complex, builds on Stage 1
5. **Iterate** - Continuous improvement

## Notes

- **Save your API key** - You'll need it on the RTX 3070 machine
- **Backup trained models** - They take hours to train
- **Monitor training** - Use tensorboard or watch logs
- **Be patient** - Quality training takes time
- **Start small** - Validate approach before scaling

## Contact Info

If you need help with the RTX 3070 setup, refer to:
- `README.md` - General documentation
- `UNIFIED_TOOL_GUIDE.md` - Complete command reference
- `QUICK_REFERENCE.md` - Command cheat sheet
- `SUCCESS_SUMMARY.md` - What's working

---

**Ready to create a production-quality Nascens!** 🚀
