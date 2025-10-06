#!/bin/bash
#
# Nascens Quick Start Script
# Runs proof-of-concept end-to-end
#

set -e  # Exit on error

echo "========================================"
echo "Nascens Training System - Quick Start"
echo "========================================"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

# Check virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📥 Installing dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check OpenAI API key
if [ -z "$OPENAI_API_KEY" ]; then
    echo "⚠️  OPENAI_API_KEY not set in environment"
    echo "Please set your OpenAI API key:"
    echo "  export OPENAI_API_KEY=your_key_here"
    echo ""
    read -p "Enter your OpenAI API key (or press Enter to skip): " api_key
    if [ -n "$api_key" ]; then
        export OPENAI_API_KEY=$api_key
    else
        echo "⚠️  Skipping data generation (requires API key)"
    fi
fi

echo ""
echo "========================================"
echo "Step 1: Generate Training Data"
echo "========================================"
echo ""

if [ -n "$OPENAI_API_KEY" ]; then
    echo "Generating 10 conversations and 3 stories..."
    python -m src.data_generation.stage1_generator \
        --conversations 10 \
        --stories 3
    echo ""
    echo "✓ Training data generated!"
else
    echo "⚠️  Skipped (no API key)"
fi

echo ""
echo "========================================"
echo "Step 2: Quick Test"
echo "========================================"
echo ""

echo "Running proof-of-concept tests..."
pytest tests/test_poc.py -v -s

echo ""
echo "========================================"
echo "✓ Quick Start Complete!"
echo "========================================"
echo ""
echo "Next steps:"
echo ""
if [ -n "$OPENAI_API_KEY" ]; then
    echo "1. Train the model:"
    echo "   python -m src.orchestrator.training_orchestrator --stage 1"
    echo ""
    echo "2. Chat with Nascens:"
    echo "   python -m src.sponsor_interface.cli --model models/stage1/[latest]/final"
else
    echo "1. Set your OpenAI API key:"
    echo "   export OPENAI_API_KEY=your_key_here"
    echo ""
    echo "2. Run this script again to generate training data"
fi
echo ""
echo "For more information, see README.md"
echo ""
