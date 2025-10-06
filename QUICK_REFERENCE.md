# Quick Reference Card

## Setup (One-time)

```bash
# Clone and enter directory
cd singular-companion

# Setup environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Set API key
export OPENAI_API_KEY=your_key_here
```

## Common Commands

### Generate Training Data
```bash
# Small dataset (PoC)
python -m src.data_generation.stage1_generator --conversations 10 --stories 3

# Medium dataset
python -m src.data_generation.stage1_generator --conversations 100 --stories 20

# Custom
python -m src.data_generation.stage1_generator --conversations N --stories M
```

### Train Model
```bash
# Stage 1 training
python -m src.orchestrator.training_orchestrator --stage 1

# With custom data file
python -m src.orchestrator.training_orchestrator --stage 1 --data path/to/data.jsonl

# Evaluate only
python -m src.orchestrator.training_orchestrator --stage 1 --eval-only --model-path path/to/model
```

### Chat with Nascens
```bash
# With trained model
python -m src.sponsor_interface.cli --model models/stage1/nascens_YYYYMMDD_HHMMSS/final

# With base (untrained) model
python -m src.sponsor_interface.cli

# CLI commands:
#   /history  - View conversation history
#   /info     - View model information
#   /clear    - Clear conversation
#   /quit     - Exit
```

### Testing
```bash
# All tests (quick)
pytest tests/test_poc.py -v -k "not data_generation"

# All tests (including slow data generation test)
pytest tests/test_poc.py -v

# Full pipeline test
python tests/test_poc.py --full

# Specific test
pytest tests/test_poc.py::test_nascens_initialization -v
```

### Test Individual Components
```bash
# Test messaging MCP
python src/mcp/messaging_mcp.py

# Test browser MCP
python src/mcp/browser_mcp.py

# Test Nascens agent
python src/agents/nascens_agent.py

# Test Trainer agent
python src/agents/trainer_agent.py
```

## File Locations

### Configuration
- `config/stage1_config.yaml` - Stage 1 training parameters
- `.env` - Environment variables (create from .env.example)

### Data
- `data/stage1/training_data.jsonl` - Generated training data
- `logs/message_history.jsonl` - Conversation logs
- `logs/browser_history.jsonl` - Web browsing logs

### Models
- `models/stage1/nascens_YYYYMMDD_HHMMSS/` - Training checkpoints
- `models/stage1/nascens_YYYYMMDD_HHMMSS/final/` - Final trained model

### Logs
- `logs/stage1_training.jsonl` - Training metrics
- `logs/stage1_evaluation.json` - Evaluation results

## Quick Troubleshooting

### OpenAI API Issues
```bash
# Check if key is set
echo $OPENAI_API_KEY

# Set key
export OPENAI_API_KEY=your_key_here

# Verify API works
python -c "from openai import OpenAI; print(OpenAI().models.list().data[0].id)"
```

### CUDA Issues
```bash
# Force CPU mode
# Edit code to use device="cpu" instead of "cuda"

# Check CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Clear CUDA cache
python -c "import torch; torch.cuda.empty_cache()"
```

### Import Issues
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check package versions
pip list | grep -E "torch|transformers|openai"
```

### Playwright Issues
```bash
# Install browser
playwright install chromium

# Or install all browsers
playwright install
```

## Configuration Quick Tweaks

### Reduce Training Time (config/stage1_config.yaml)
```yaml
training:
  num_epochs: 1        # Instead of 3
  batch_size: 16       # Larger if you have memory
  save_steps: 10000    # Less frequent saves
```

### Reduce Model Size
```yaml
model:
  size: "small"        # 124M params (default)
  # size: "medium"     # 355M params
  # size: "large"      # 774M params
```

### Adjust Data Generation
```yaml
data_generation:
  num_conversations: 50    # Adjust as needed
  num_stories: 10          # Adjust as needed
```

### Golden Rule Frequency
```yaml
golden_rule:
  frequency: 0.1       # 10% of examples
  # frequency: 0.2     # 20% of examples
```

## Directory Quick Create
```bash
# Create all necessary directories
mkdir -p data/{stage1,stage2,stage3,training_datasets}
mkdir -p models/{stage1,stage2,stage3,complete,differentiated}
mkdir -p logs
```

## Git Quick Setup
```bash
# Initialize repo (if not done)
git init
git add .
git commit -m "Initial Nascens implementation"

# Ignore large files
echo "models/*" >> .gitignore
echo "data/*/training_data.jsonl" >> .gitignore
echo "venv/" >> .gitignore
```

## Performance Tips

### Speed Up Data Generation
- Use gpt-4o-mini (default, already set)
- Generate in batches
- Run multiple generators in parallel (advanced)

### Speed Up Training
- Use GPU if available (automatic)
- Increase batch_size if you have RAM
- Reduce num_epochs for quick tests
- Use smaller model size for PoC

### Reduce Costs
- Use gpt-4o-mini (default)
- Generate training data once, reuse
- Start with small datasets
- Incremental training approach

## Quick Scripts

### Generate → Train → Chat (Full Pipeline)
```bash
#!/bin/bash
source venv/bin/activate
python -m src.data_generation.stage1_generator --conversations 50 --stories 10
python -m src.orchestrator.training_orchestrator --stage 1
latest=$(ls -td models/stage1/nascens_*/ | head -1)
python -m src.sponsor_interface.cli --model "${latest}final"
```

### Daily Development Loop
```bash
#!/bin/bash
source venv/bin/activate
pytest tests/test_poc.py -v -k "not data_generation"
echo "Tests passed! Ready to work."
```

## Documentation Quick Links

- **README.md** - Getting started guide
- **CLAUDE.md** - For AI assistants
- **SUCCESS_SUMMARY.md** - What's working
- **IMPLEMENTATION_STATUS.md** - Development roadmap
- **FIXES_APPLIED.md** - Troubleshooting guide
- **basic-idea.md** - Original concept
- **ai-companion-design.md** - Detailed design

## Key Parameters to Remember

| Parameter | Default | PoC | Production |
|-----------|---------|-----|------------|
| Conversations | 100 | 10 | 5,000 |
| Stories | 10 | 3 | 100 |
| Model Size | small | small | medium |
| Epochs | 3 | 1 | 3-5 |
| Batch Size | 8 | 8 | 16-32 |

## Environment Variables

```bash
# Required
export OPENAI_API_KEY=sk-...

# Optional
export MODEL_SIZE=small
export DEVICE=cuda  # or cpu
export BATCH_SIZE=8
```

## Version Info

- Python: 3.8+
- PyTorch: 2.0+
- Transformers: 4.30+
- OpenAI: 1.0+

---

**Quick Start**: `./quickstart.sh`
**Test CLI**: `./test_cli.sh`
