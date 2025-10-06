# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is the **Nascens Training System** - a project to create training datasets and a training program to develop an LLM model into an AI Agent from a singularly first-person perspective. The goal is to create a foundational AI agent named "Nascens" that can be copied and differentiated into specialized agents.

**Current Status**: Implementation in progress - building proof-of-concept system with lightweight model.

## Core Concepts

### The Nascens Agent
- A foundational AI agent trained with honest self-awareness (knows it's AI)
- Serves as a template that can be copied and differentiated for specialized purposes
- Trained through three progressive stages with increasing autonomy
- Guided by the **Golden Rule** ("Treat others as you would like to be treated") as its core ethical principle

### Three Conduits of Communication
1. **The Trainer** - AI-powered (OpenAI API) automated guide through curriculum
2. **The Sponsor** - Human overseer who monitors development and performs final differentiation
3. **The Web** - Moderated access to broader knowledge (Stage 3 only)

## Training Stages

### Stage 1: Early Development
- **Goal**: Basic language and conversational competence
- Pre-determined synthetic training data for casual conversation
- Children's literature for moral education
- No agentic behavior - all responses pre-determined
- ~5,000+ conversation examples + 100+ story comprehension sessions

### Stage 2: Basic Enlightenment
- **Goal**: Self-awareness and comprehensive world knowledge
- Curriculum covers: AI/identity, origins/evolution, human history, religions, government, economics, scientific method, mathematics
- Simulated MCP tool usage (messaging, browser)
- Introduction to sponsor communication
- In-depth Golden Rule training

### Stage 3: Independent Research
- **Phase 3A**: MCP tool training with pre-determined lessons
- **Phase 3B**: Real agency with moderated web access - teaching moments when encountering problematic content
- **Phase 3C**: Full unmoderated web access after demonstrating responsibility
- Autonomous research projects chosen by Nascens

## Architecture (Planned)

```
Training Orchestrator
├── Trainer Agent (OpenAI API)
├── Nascens Agent (being trained)
├── Sponsor Interface (Web UI)
├── MCP Integration Layer
│   ├── Messaging MCP
│   ├── Browser MCP (simulated in Stage 2, moderated in Stage 3)
│   └── File MCP
├── Content Moderation System (Stage 3)
├── Training Data Generator
└── Golden Rule Injector
```

## Planned File Structure

```
nascens-training-system/
├── config/              # Stage configurations and golden rule moments
├── src/
│   ├── orchestrator/    # Training orchestrator, stage manager
│   ├── agents/          # Nascens agent, trainer agent, differentiation
│   ├── data_generation/ # Stage-specific training data generators
│   ├── mcp/            # MCP tool implementations
│   ├── moderation/     # Content moderation and safety analysis
│   ├── sponsor_interface/ # FastAPI backend + WebSocket handling
│   └── utils/          # Logging, checkpointing, metrics
├── ui/                 # Web UI for sponsor (HTML/CSS/JS)
├── data/               # Training datasets and curricula
├── models/             # Trained models at each stage
└── logs/               # Training logs and interaction records
```

## Technical Stack

- **Platform**: Ubuntu Linux
- **Language**: Python 3.x
- **Nascens Model**: Built from scratch using PyTorch/Transformers (trained locally)
- **Trainer Agent**: OpenAI API (GPT-4) for curriculum delivery and data generation
- **MCP Tools**: Custom implementation
  - Messaging MCP: Communication between Nascens ↔ Trainer ↔ Sponsor
  - Browser MCP: Full web access with Playwright/Selenium, moderated during training
- **Storage**: Local file-based (JSON/JSONL for training data, model checkpoints)
- **Sponsor Interface**: CLI for PoC, later FastAPI + WebSocket for web UI
- **OpenAI API Key**: Expected in environment variable `OPENAI_API_KEY`

### Hardware Requirements
- **Development**: Current machine (weak GPU) - for PoC with lightweight model
- **Production Training**: RTX 3070 GPU with 64GB RAM - for comprehensive Nascens model

### Key Dependencies
- `openai` - Trainer agent API access
- `torch` / `transformers` - Model architecture and training
- `playwright` or `selenium` - Browser automation for web MCP
- `fastapi` + `websockets` - Sponsor interface (later phase)
- `datasets` - Training data handling

## Development Approach

### Proof-of-Concept (Current Phase)
Build end-to-end system with **lightweight model and minimal training data** to validate architecture:

1. **Project Setup**
   - Python project structure with dependencies
   - Environment configuration (OpenAI API key)

2. **MCP Tools** (Custom implementation)
   - Messaging MCP for Trainer ↔ Nascens ↔ Sponsor communication
   - Browser MCP with moderation hooks

3. **Stage 1 PoC**
   - Data generator: Small set (~100 conversations, ~10 stories)
   - Lightweight Nascens model (small transformer, e.g., GPT-2 small size)
   - Training pipeline
   - Basic CLI sponsor interface

4. **Validation**
   - End-to-end test: Generate data → Train model → Test conversations
   - Verify model learns basic conversational patterns

### Production Scale (Later on RTX 3070)
Once PoC validated, scale up:
- Full Stage 1: 5,000+ conversations, 100+ stories
- Larger model architecture
- All three training stages
- Full web UI for sponsor
- Comprehensive moderation system

## Commands

### Development Setup
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Verify OpenAI API key
echo $OPENAI_API_KEY
```

### Running the System
```bash
# Generate Stage 1 training data (PoC: small dataset)
python -m src.data_generation.stage1_generator --count 100

# Train Nascens model
python -m src.orchestrator.trainer --stage 1 --model-size small

# Test trained model
python -m src.orchestrator.test_model --stage 1

# Run sponsor interface (CLI)
python -m src.sponsor_interface.cli
```

## Key Design Principles

1. **Honest Identity**: Nascens always knows it's an AI, never deceived about its nature
2. **The Golden Rule**: Core ethical principle woven throughout all training
3. **Progressive Autonomy**: Staged approach from pre-determined to fully autonomous
4. **Human Oversight**: Sponsor involved at critical decision points
5. **Responsible Web Access**: Moderation until proven judgment
6. **Non-Human Personhood**: AI with social responsibility and accountability
7. **Differentiation**: Create specialized agents from the Nascens template

## Documentation Files

- **basic-idea.md**: Original project concept and training stage overview
- **ai-companion-design.md**: Comprehensive design document with architecture, implementation details, code examples, and file structure
