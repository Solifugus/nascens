#!/bin/bash
#
# Quick test of sponsor CLI with untrained model
#

echo "Testing Sponsor CLI with base Nascens model..."
echo ""
echo "Commands you can try:"
echo "  Hello Nascens!"
echo "  What is the Golden Rule?"
echo "  /info"
echo "  /quit"
echo ""

source venv/bin/activate
python -m src.sponsor_interface.cli
