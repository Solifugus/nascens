# New Features Added

**Date**: 2025-10-06

## 🎉 Two Major Features Added

### 1. Unified Training Pipeline Tool

**Single command for complete training**: `./nascens`

**What it does**:
- Combines all steps: data generation → training → evaluation
- Provides simple presets (quick, dev, production)
- Eliminates need to remember multiple commands

**Usage**:
```bash
# Quick test (3 minutes)
./nascens train --preset quick

# Development training (1-2 hours)
./nascens train --preset dev

# Production training (6-10 hours on GPU)
./nascens train --preset production

# Help
./nascens help
```

**All commands now unified**:
- `./nascens train` - Complete pipeline
- `./nascens generate` - Data only
- `./nascens chat` - Sponsor interface
- `./nascens test` - Run tests
- `./nascens texts` - Manage text library
- `./nascens info` - System status

### 2. Text Library System

**Add essays, books, and documents to Nascens' education!**

**What it does**:
- Store educational texts in `data/texts/`
- Automatically process texts into training examples
- Trainer guides Nascens through reading and discussion
- Texts become part of training data

**Directory structure**:
```
data/texts/
├── essays/        - Opinion pieces
├── philosophy/    - Philosophical writings
├── science/       - Scientific texts
├── history/       - Historical documents
├── literature/    - Literary works
├── ethics/        - Ethical discussions
├── technology/    - Tech and AI topics
└── general/       - General interest
```

**Usage**:
```bash
# View texts
./nascens texts scan

# Add a text
./nascens texts add --title "My Essay" --file essay.txt --category ethics

# Training automatically includes texts
./nascens train --preset dev
```

**Example texts included**:
- The Golden Rule Across Cultures
- What is Consciousness?

## How They Work Together

### Old Way:
```bash
# Generate data
python -m src.data_generation.stage1_generator --conversations 100 --stories 20

# Train model
python -m src.orchestrator.training_orchestrator --stage 1

# Chat
python -m src.sponsor_interface.cli --model models/stage1/[path]/final
```

### New Way:
```bash
# Add your texts
./nascens texts add --title "Philosophy Essay" --file essay.txt --category philosophy

# Run complete pipeline
./nascens train --preset dev

# Chat
./nascens chat
```

Much simpler! 🎉

## File Locations

### New Files Created

**Pipeline tool**:
- `src/orchestrator/pipeline.py` (400+ lines)

**Text library**:
- `src/data_generation/text_library.py` (600+ lines)

**Unified command**:
- `nascens` (executable script)

**Example texts**:
- `data/texts/ethics/the_golden_rule.txt`
- `data/texts/philosophy/what_is_consciousness.txt`

**Documentation**:
- `UNIFIED_TOOL_GUIDE.md` (complete guide)
- `data/texts/README.md` (text library help)

## Technical Details

### Pipeline Architecture

The pipeline orchestrates four steps:

1. **Generate Data**
   - Conversations via OpenAI API
   - Story comprehension
   - Text library processing
   - JSONL export

2. **Train Model**
   - Load dataset
   - Initialize/load model
   - HuggingFace training
   - Save checkpoints

3. **Evaluate**
   - Test prompts
   - Generate responses
   - Save results

4. **Finalize**
   - Report location
   - Show next steps

### Text Processing

For each text:

1. **Scan** - Find all `.txt` files in categories
2. **Parse** - Extract title, author, content
3. **Chunk** - Split long texts (~2000 chars each)
4. **Generate** - Create trainer-led discussion via OpenAI
5. **Format** - Convert to training examples
6. **Include** - Add to training dataset

Result: Nascens learns from curated educational materials!

## Cost Impact

### Text Processing Costs

Each text chunk costs ~$0.01-0.02 to process (gpt-4o-mini).

**Examples**:
- Short essay (1 chunk): $0.01
- Medium article (3 chunks): $0.03
- Long text (10 chunks): $0.10

**Recommendation**: Start with 5-10 carefully selected texts.

## Testing

Both new features are tested:

```bash
# Test pipeline
./nascens test

# Test text library
./nascens texts scan
./nascens texts process
```

## Examples

### Example 1: Quick Test
```bash
./nascens train --preset quick
```
Output:
- 10 conversations
- 3 stories
- 2 text-based examples
- 15 total training examples
- ~3 minutes
- No training (just data)

### Example 2: Development Training
```bash
# Add custom text
./nascens texts add --title "AI Ethics" --file my_essay.txt --category ethics

# Train with everything
./nascens train --preset dev

# Chat with result
./nascens chat --model models/stage1/[latest]/final
```
Output:
- 100 conversations
- 20 stories
- ~3-5 text examples
- ~125 total examples
- ~1-2 hours on CPU
- Trained model ready

### Example 3: Custom Configuration
```bash
./nascens train \
  --conversations 200 \
  --stories 30 \
  --model-size medium
```

## Benefits

### Unified Pipeline
✅ **Simpler** - One command instead of many
✅ **Faster** - No manual steps between phases
✅ **Presets** - Quick test, dev, production
✅ **Flexible** - Still supports custom config
✅ **Integrated** - Includes text library automatically

### Text Library
✅ **Educational** - Add curated learning materials
✅ **Automatic** - Processes texts into training data
✅ **Organized** - Categories for different topics
✅ **Scalable** - Add unlimited texts
✅ **Flexible** - Any length, auto-chunks

## Migration Guide

No migration needed! Old commands still work:

```bash
# Old way still works
python -m src.data_generation.stage1_generator --conversations 10 --stories 3
python -m src.orchestrator.training_orchestrator --stage 1

# New way (recommended)
./nascens train --preset dev
```

## Next Steps

1. **Try quick test**:
   ```bash
   ./nascens train --preset quick
   ```

2. **Add your texts**:
   ```bash
   ./nascens texts add --title "..." --file text.txt --category philosophy
   ```

3. **Run dev training**:
   ```bash
   ./nascens train --preset dev
   ```

4. **Chat with Nascens**:
   ```bash
   ./nascens chat
   ```

## Documentation

- **UNIFIED_TOOL_GUIDE.md** - Complete guide (read this!)
- **data/texts/README.md** - Text library details
- **QUICK_REFERENCE.md** - Updated with new commands

## Summary

You now have:
1. ✅ Single unified command for everything
2. ✅ Text library system for custom education
3. ✅ Simple presets (quick/dev/production)
4. ✅ Example texts included
5. ✅ Complete documentation

**Everything is simpler and more powerful!** 🚀
