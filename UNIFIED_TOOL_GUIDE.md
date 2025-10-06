# Nascens Unified Tool Guide

## Overview

You now have a **single command** (`./nascens`) that handles everything:
- Complete training pipelines
- Data generation
- Text library management
- Chat interface
- Testing
- System information

## Quick Start

### 1. Quick Test (2-3 minutes)
Generate small dataset, no training:
```bash
./nascens train --preset quick
```

### 2. Development Training (30-60 minutes)
Generate data + train small model:
```bash
./nascens train --preset dev
```

### 3. Production Training (3-5 hours)
Large dataset + medium model:
```bash
./nascens train --preset production
```

## Complete Command Reference

### Training Pipeline

**Presets** (easiest way):
```bash
./nascens train --preset quick        # 10 conv, 3 stories, no training
./nascens train --preset dev          # 100 conv, 20 stories, small model
./nascens train --preset production   # 1000 conv, 100 stories, medium model
```

**Custom Configuration**:
```bash
./nascens train --conversations 50 --stories 10
./nascens train --conversations 200 --stories 30 --model-size medium
./nascens train --no-texts                      # Don't include text library
```

**Data Only** (skip training):
```bash
./nascens generate --conversations 100 --stories 20
```

### Text Library

**Initialize** (done already):
```bash
./nascens texts init
```

**View texts**:
```bash
./nascens texts scan
```

**Add a text file**:
```bash
./nascens texts add --title "My Essay" --file path/to/essay.txt --category ethics

# Categories: essays, philosophy, science, history, literature, ethics, technology, general
```

**Add text directly**:
```bash
./nascens texts add --title "Short Thought" --content "Your text here..." --category essays
```

**Process texts** (test processing):
```bash
./nascens texts process
```

### Chat Interface

**Chat with base model**:
```bash
./nascens chat
```

**Chat with trained model**:
```bash
./nascens chat --model models/stage1/nascens_YYYYMMDD_HHMMSS/final
```

**Chat with latest model**:
```bash
latest=$(ls -td models/stage1/nascens_*/ | head -1)
./nascens chat --model "${latest}final"
```

### Testing

**Quick tests** (skip slow ones):
```bash
./nascens test --quick
```

**All tests**:
```bash
./nascens test
```

### System Information

**Basic info**:
```bash
./nascens info
```

**List trained models**:
```bash
./nascens info --models
```

**Help**:
```bash
./nascens help
```

## Text Library System

### Adding Educational Texts

The text library is located in `data/texts/` with these categories:

```
data/texts/
├── essays/        - Opinion pieces and essays
├── philosophy/    - Philosophical writings
├── science/       - Scientific texts
├── history/       - Historical documents
├── literature/    - Literary works (excerpts)
├── ethics/        - Ethical discussions
├── technology/    - Technology and AI topics
└── general/       - General interest texts
```

### Text File Format

Create a `.txt` file with this format:

```
Title of the Text
by Author Name

The actual content of the text starts here.

It can include multiple paragraphs.
Each paragraph separated by blank lines.

The text can be as long as needed - it will be
automatically split into manageable chunks for training.
```

**Example**: `data/texts/ethics/my_essay.txt`
```
The Importance of Kindness
by Me

Kindness is fundamental to human society...

[rest of your essay]
```

### How Texts Are Used

When you run training with text library enabled (default):

1. **All texts are scanned** from `data/texts/*/`
2. **Each text is processed** by OpenAI API into training examples
3. **Trainer guides Nascens** through reading and discussion
4. **Key ideas are explored** with questions and answers
5. **Connections made** to other concepts like Golden Rule

The result: Nascens learns from your curated texts!

### Example Texts Included

We've included 2 example texts:
- **The Golden Rule Across Cultures** (ethics) - How different cultures express the Golden Rule
- **What is Consciousness?** (philosophy) - Discussion of consciousness and AI

### Adding More Texts

**From a file**:
```bash
./nascens texts add \
  --title "Letter from Birmingham Jail" \
  --author "Martin Luther King Jr." \
  --file mlk_letter.txt \
  --category history
```

**From the web** (manually download first):
```bash
# Download text file, then:
./nascens texts add --title "..." --file downloaded.txt --category science
```

**Write directly**:
Create a file in `data/texts/category/filename.txt` following the format above.

### Suggested Texts to Add

**Philosophy**:
- Plato's Cave allegory
- Descartes' Meditations (excerpts)
- Russell on Philosophy

**Science**:
- Carl Sagan essays
- Darwin on evolution
- Einstein's popular writings

**Ethics**:
- Kant's ethical writings
- Utilitarianism intro
- Virtue ethics

**History**:
- Founding documents
- Historical speeches
- Primary sources

**Literature**:
- Fables with morals
- Classic short stories
- Meaningful poetry

## Training Pipeline Workflow

### What Happens in Each Step

**Step 1: Generate Data**
- Creates conversations using OpenAI API
- Generates story comprehension sessions
- Reads and processes texts from library
- Exports to JSONL format

**Step 2: Train Model**
- Loads training data
- Initializes or loads Nascens model
- Trains with HuggingFace Trainer
- Saves checkpoints

**Step 3: Evaluate**
- Tests model with sample prompts
- Generates responses
- Saves evaluation results

**Step 4: Finalize**
- Provides model path
- Shows next steps

### Monitoring Progress

Training outputs:
- Real-time progress in terminal
- Logs in `logs/`
- TensorBoard data in `logs/tensorboard/`

View TensorBoard:
```bash
source venv/bin/activate
tensorboard --logdir logs/tensorboard
```

## Example Workflows

### Workflow 1: Quick Test Everything

```bash
# 1. Check system
./nascens info

# 2. Quick data generation test
./nascens generate --preset quick

# 3. View what was generated
head data/stage1/training_data.jsonl

# 4. Run tests
./nascens test --quick
```

### Workflow 2: Add Custom Texts and Train

```bash
# 1. Add your texts
./nascens texts add --title "My Essay" --file my_essay.txt --category ethics

# 2. Verify texts
./nascens texts scan

# 3. Generate data (includes texts)
./nascens generate --conversations 50 --stories 10

# 4. Train model
./nascens train --conversations 50 --stories 10 --model-size small

# 5. Chat with trained model
latest=$(ls -td models/stage1/nascens_*/ | head -1)
./nascens chat --model "${latest}final"
```

### Workflow 3: Development Cycle

```bash
# Morning: Generate training data
./nascens generate --preset dev

# Afternoon: Start training (takes 1-2 hours on CPU)
./nascens train --skip-training=false --preset dev

# Evening: Chat and evaluate
./nascens chat --model models/stage1/[latest]/final

# Refine: Add more texts, regenerate, retrain
```

### Workflow 4: Production on RTX 3070

```bash
# 1. Add comprehensive text library
for file in my_texts/*.txt; do
  ./nascens texts add --title "..." --file "$file" --category philosophy
done

# 2. Generate large dataset
./nascens generate --conversations 1000 --stories 100

# 3. Train medium model (6-10 hours)
./nascens train --skip-training=false \
  --conversations 1000 \
  --stories 100 \
  --model-size medium

# 4. Evaluate thoroughly
./nascens chat --model models/stage1/[latest]/final
```

## Configuration

### Presets Explained

**quick**:
- 10 conversations
- 3 stories
- Skip training
- ~2-3 minutes
- Purpose: Test data generation

**dev**:
- 100 conversations
- 20 stories
- Small model
- ~1-2 hours total
- Purpose: Development and testing

**production**:
- 1,000 conversations
- 100 stories
- Medium model
- ~6-10 hours (GPU)
- Purpose: Production-quality Nascens

### Custom Configuration

Edit `config/stage1_config.yaml`:

```yaml
data_generation:
  num_conversations: 100  # Your custom count
  num_stories: 20         # Your custom count

model:
  size: "small"           # small, medium, or large

training:
  num_epochs: 3           # Training iterations
  batch_size: 8           # Adjust based on RAM
  learning_rate: 5e-5     # Training rate

golden_rule:
  frequency: 0.1          # 10% of examples
```

## Tips and Tricks

### Cost Management

**OpenAI API costs** (approximate with gpt-4o-mini):
- 10 conversations + 3 stories: ~$0.01-0.05
- 100 conversations + 20 stories: ~$0.10-0.50
- 1,000 conversations + 100 stories: ~$1-5

**Minimize costs**:
1. Generate data once, reuse for multiple training runs
2. Start small, scale up
3. Use dev preset first to validate

### Training Time

**CPU** (weak):
- 50 examples: 20-30 min
- 100 examples: 1-2 hours
- 1000 examples: 10-20 hours

**GPU** (RTX 3070):
- 100 examples: 15-30 min
- 1000 examples: 1-2 hours (small model)
- 1000 examples: 3-5 hours (medium model)

### Quality vs Quantity

**Better approach**:
- 100 high-quality examples > 1000 mediocre ones
- Curate texts carefully
- Review generated conversations
- Iterative refinement

**Recommendation**:
Start with 50-100 examples, train, evaluate quality, then scale up.

## Troubleshooting

### OpenAI API Issues

```bash
# Check API key
echo $OPENAI_API_KEY

# Set if not set
export OPENAI_API_KEY=sk-...

# Test API
./nascens generate --conversations 1 --stories 1
```

### Training Issues

```bash
# Force CPU if GPU issues
# Edit: src/agents/nascens_agent.py
# Change: device="cuda" → device="cpu"

# Or set in environment
export CUDA_VISIBLE_DEVICES=""
```

### Text Processing Issues

```bash
# Check text format
cat data/texts/ethics/my_text.txt

# Test processing single text
./nascens texts process
```

## Next Steps

1. **Add your texts** - Curate educational materials
2. **Generate data** - Use dev preset
3. **Train model** - Start with small model
4. **Evaluate** - Chat and test
5. **Iterate** - Refine and retrain
6. **Scale up** - Move to production when ready

## Support

- **README.md** - Getting started
- **QUICK_REFERENCE.md** - Command cheat sheet
- **SUCCESS_SUMMARY.md** - System status
- **CLAUDE.md** - For AI assistants
- **data/texts/README.md** - Text library details

Run `./nascens help` anytime for command reference.

---

**You're ready to train Nascens!** 🚀
