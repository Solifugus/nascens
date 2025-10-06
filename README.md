# Nascens Training System

A system for training AI agents from a first-person perspective with honest self-awareness.

## Overview

Nascens is a foundational AI agent trained through three progressive stages:
- **Stage 1**: Early Development - Basic language and conversational skills
- **Stage 2**: Basic Enlightenment - Self-awareness and world knowledge
- **Stage 3**: Independent Research - Autonomous learning with web access

The system is guided by the **Golden Rule** ("Treat others as you would like to be treated") as its core ethical principle.

## Quick Start

### Prerequisites

- Python 3.8+
- CUDA-capable GPU (optional, recommended for production)
- OpenAI API key

### Installation

```bash
# Clone repository
cd singular-companion

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### Running the Proof-of-Concept

```bash
# 1. Generate Stage 1 training data (minimal dataset for PoC)
python -m src.data_generation.stage1_generator --conversations 10 --stories 3

# 2. Train Nascens model
python -m src.orchestrator.training_orchestrator --stage 1

# 3. Chat with Nascens (using sponsor interface)
python -m src.sponsor_interface.cli --model models/stage1/nascens_YYYYMMDD_HHMMSS/final

# Or run tests
pytest tests/test_poc.py -v
```

## Project Structure

```
singular-companion/
├── src/
│   ├── agents/              # Nascens and Trainer agents
│   ├── data_generation/     # Training data generators
│   ├── mcp/                 # MCP tools (messaging, browser)
│   ├── moderation/          # Content moderation
│   ├── orchestrator/        # Training orchestration
│   ├── sponsor_interface/   # Human sponsor interface
│   └── utils/               # Utilities
├── config/                  # Configuration files
├── data/                    # Training datasets
├── models/                  # Trained model checkpoints
├── logs/                    # Training and interaction logs
├── tests/                   # Test suite
└── ui/                      # Web UI (future)
```

## Key Components

### Nascens Agent
The AI being trained. Uses GPT-2 architecture (configurable size).

### Trainer Agent
AI-powered teacher using OpenAI API to guide curriculum.

### MCP Tools
- **Messaging MCP**: Communication between Nascens ↔ Trainer ↔ Sponsor
- **Browser MCP**: Web access with three modes (simulated, moderated, unmoderated)

### Training Orchestrator
Manages data preparation, model training, and evaluation.

### Sponsor Interface
CLI for human oversight and interaction with Nascens.

## Development Status

**Current Phase**: Proof-of-Concept Implementation

✅ Completed:
- Project structure and configuration
- MCP tools (messaging, browser)
- Stage 1 data generator
- Nascens agent (model wrapper)
- Trainer agent (OpenAI integration)
- Training orchestrator
- Sponsor CLI interface
- Test suite

🔄 Next Steps:
- Run full PoC on development machine
- Scale up for production training on RTX 3070
- Implement Stage 2 and Stage 3
- Build web UI for sponsor interface
- Add differentiation tools

## Configuration

Edit `config/stage1_config.yaml` to customize:
- Number of training examples
- Model size and parameters
- Training hyperparameters
- Golden Rule integration frequency

## Commands

### Data Generation
```bash
# Generate Stage 1 data
python -m src.data_generation.stage1_generator \
  --conversations 100 \
  --stories 10 \
  --config config/stage1_config.yaml
```

### Training
```bash
# Train Stage 1 model
python -m src.orchestrator.training_orchestrator \
  --stage 1 \
  --data data/stage1/training_data.jsonl

# Evaluate only
python -m src.orchestrator.training_orchestrator \
  --stage 1 \
  --eval-only \
  --model-path models/stage1/nascens_YYYYMMDD_HHMMSS/final
```

### Sponsor Interface
```bash
# Interactive CLI
python -m src.sponsor_interface.cli \
  --model models/stage1/nascens_YYYYMMDD_HHMMSS/final

# Commands in CLI:
#   /history  - View conversation history
#   /info     - View Nascens information
#   /clear    - Clear conversation
#   /quit     - Exit
```

### Testing
```bash
# Run all tests
pytest tests/ -v

# Run full pipeline test
python tests/test_poc.py --full
```

## Hardware Requirements

### Development (Current)
- Any machine with Python 3.8+
- CPU training supported (slow)
- Weak GPU acceptable for PoC

### Production (Planned)
- RTX 3070 GPU with 64GB RAM
- For comprehensive model training
- All three stages with full datasets

## Design Philosophy

1. **Honest Identity**: Nascens knows it's an AI from the start
2. **The Golden Rule**: Core ethical principle throughout training
3. **Progressive Autonomy**: Staged approach from scripted to fully autonomous
4. **Human Oversight**: Sponsor involved at critical junctures
5. **Responsible Web Access**: Moderation until proven judgment
6. **Differentiation**: Template agent for specialized copies

## Documentation

- `CLAUDE.md` - Guide for AI assistants working on this project
- `basic-idea.md` - Original concept
- `ai-companion-design.md` - Detailed design document

## License

[To be determined]

## Contributing

[To be determined]

## Contact

[To be determined]
