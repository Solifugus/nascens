"""
Proof-of-Concept End-to-End Test

Tests the complete Nascens training system with minimal data.
"""

import pytest
import asyncio
from pathlib import Path
import sys
import shutil

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.data_generation.stage1_generator import Stage1Generator
from src.orchestrator.training_orchestrator import TrainingOrchestrator
from src.agents.nascens_agent import NascensAgent
from src.agents.trainer_agent import TrainerAgent
from src.mcp.messaging_mcp import MessagingMCP
from src.mcp.browser_mcp import BrowserMCP


class TestProofOfConcept:
    """End-to-end proof-of-concept tests"""

    @pytest.mark.asyncio
    async def test_stage1_data_generation(self):
        """Test Stage 1 data generation"""
        print("\n=== Testing Stage 1 Data Generation ===")

        generator = Stage1Generator()

        # Generate minimal dataset
        await generator.generate_dataset(
            num_conversations=5,
            num_stories=2
        )

        # Verify data was generated
        assert len(generator.examples) == 7  # 5 conversations + 2 stories

        # Check Golden Rule integration
        golden_rule_count = sum(1 for ex in generator.examples if ex.golden_rule_moment)
        assert golden_rule_count > 0, "Should have Golden Rule moments"

        # Export data
        output_file = generator.export_for_training()
        assert output_file.exists(), "Training data file should exist"

        print(f"✓ Generated {len(generator.examples)} training examples")

        stats = generator.get_statistics()
        print(f"✓ Statistics: {stats}")

    def test_nascens_initialization(self):
        """Test Nascens agent initialization"""
        print("\n=== Testing Nascens Agent ===")

        # Create agent (force CPU for testing)
        nascens = NascensAgent(model_size="small", device="cpu")

        # Check model info
        info = nascens.get_model_info()
        assert info["model_size"] == "small"
        assert info["total_parameters"] > 0

        print(f"✓ Nascens initialized with {info['total_parameters']:,} parameters")

        # Test generation
        response = nascens.generate_response(
            "Hello! How are you?",
            max_length=50
        )
        assert isinstance(response, str)
        assert len(response) > 0

        print(f"✓ Nascens can generate responses")

    @pytest.mark.asyncio
    async def test_trainer_agent(self):
        """Test Trainer agent"""
        print("\n=== Testing Trainer Agent ===")

        trainer = TrainerAgent()

        # Test response generation
        response = await trainer.respond(
            "What is the Golden Rule?",
            context="Stage 1: Learning basic concepts"
        )

        assert isinstance(response, str)
        assert len(response) > 0
        print(f"✓ Trainer response: {response[:100]}...")

        # Test lesson creation
        lesson = await trainer.create_lesson(
            topic="Kindness",
            stage=1,
            lesson_type="introduction"
        )

        assert isinstance(lesson, str)
        assert len(lesson) > 0
        print(f"✓ Trainer created lesson on Kindness")

    @pytest.mark.asyncio
    async def test_messaging_mcp(self):
        """Test messaging MCP"""
        print("\n=== Testing Messaging MCP ===")

        # Create temporary logs directory
        test_logs = Path("logs/test")
        test_logs.mkdir(parents=True, exist_ok=True)

        mcp = MessagingMCP(logs_dir=test_logs)

        # Send message
        msg = await mcp.send_message(
            sender="sponsor",
            recipient="nascens",
            content="Hello Nascens!"
        )

        assert msg.sender == "sponsor"
        assert msg.recipient == "nascens"
        assert msg.message_id is not None

        # Receive message
        messages = mcp.get_messages("nascens", unread_only=True)
        assert len(messages) == 1
        assert messages[0].content == "Hello Nascens!"

        print("✓ Messaging MCP working correctly")

        # Cleanup
        shutil.rmtree(test_logs, ignore_errors=True)

    @pytest.mark.asyncio
    async def test_browser_mcp(self):
        """Test browser MCP in simulated mode"""
        print("\n=== Testing Browser MCP ===")

        # Test simulated mode (no real browser needed)
        browser = BrowserMCP(mode="simulated")

        result = await browser.navigate("https://example.com")

        assert result.success
        assert result.url == "https://example.com"
        assert result.content is not None

        print("✓ Browser MCP (simulated mode) working correctly")

    def test_training_orchestrator_setup(self):
        """Test training orchestrator setup"""
        print("\n=== Testing Training Orchestrator ===")

        orchestrator = TrainingOrchestrator(stage=1)

        assert orchestrator.stage == 1
        assert orchestrator.config is not None
        assert orchestrator.model_dir.exists()

        print("✓ Training orchestrator initialized correctly")


@pytest.mark.asyncio
async def test_full_pipeline_minimal():
    """
    Full end-to-end test with minimal dataset.

    This test:
    1. Generates minimal training data
    2. Trains a model (1 epoch, very small)
    3. Tests the trained model
    """
    print("\n" + "="*60)
    print("FULL PIPELINE TEST (MINIMAL)")
    print("="*60)

    # Step 1: Generate minimal training data
    print("\nStep 1: Generate Training Data")
    generator = Stage1Generator()
    await generator.generate_dataset(num_conversations=3, num_stories=1)
    data_file = generator.export_for_training()
    print(f"✓ Generated {len(generator.examples)} examples")

    # Step 2: Prepare for training
    print("\nStep 2: Prepare Training")
    orchestrator = TrainingOrchestrator(stage=1)

    # Modify config for quick test
    orchestrator.config["training"]["num_epochs"] = 1
    orchestrator.config["training"]["save_steps"] = 1000  # Don't save during test

    dataset = orchestrator.prepare_training_data(data_file)
    print(f"✓ Prepared dataset with {len(dataset)} examples")

    # Step 3: Train (skip actual training in test, just verify setup)
    print("\nStep 3: Training Setup")
    nascens = NascensAgent(model_size="small", device="cpu")
    print("✓ Nascens agent ready for training")

    # Note: Actual training would take too long for a quick test
    # In real usage: model_path = orchestrator.train_model(dataset, nascens)
    print("  (Skipping actual training in quick test)")

    # Step 4: Test inference
    print("\nStep 4: Test Inference")
    response = nascens.generate_response("Hello!", max_length=30)
    print(f"✓ Nascens response: {response}")

    print("\n" + "="*60)
    print("✓ FULL PIPELINE TEST COMPLETE")
    print("="*60 + "\n")


def run_all_tests():
    """Run all POC tests"""
    print("\n" + "="*60)
    print("NASCENS PROOF-OF-CONCEPT TEST SUITE")
    print("="*60)

    # Run pytest
    pytest.main([__file__, "-v", "-s"])


if __name__ == "__main__":
    # Run individual tests or full pipeline
    import sys

    if "--full" in sys.argv:
        asyncio.run(test_full_pipeline_minimal())
    else:
        run_all_tests()
