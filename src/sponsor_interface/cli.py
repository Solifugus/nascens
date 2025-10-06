"""
Sponsor CLI Interface

Command-line interface for the human sponsor to interact with Nascens.
"""

import asyncio
from pathlib import Path
from typing import Optional
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.mcp.messaging_mcp import MessagingMCP
from src.agents.nascens_agent import NascensAgent
from src.agents.trainer_agent import TrainerAgent


class SponsorCLI:
    """
    Command-line interface for sponsor to interact with Nascens.

    Features:
    - Send messages to Nascens
    - View message history
    - Monitor training progress
    - View Nascens' status
    """

    def __init__(
        self,
        nascens_model_path: Optional[Path] = None,
        logs_dir: Path = Path("logs")
    ):
        """
        Initialize sponsor CLI.

        Args:
            nascens_model_path: Path to trained Nascens model
            logs_dir: Directory for logs
        """
        self.messaging = MessagingMCP(logs_dir=logs_dir)
        self.trainer = TrainerAgent()

        # Load Nascens if model exists
        if nascens_model_path and nascens_model_path.exists():
            print(f"Loading Nascens from {nascens_model_path}")
            self.nascens = NascensAgent(model_path=nascens_model_path)
        else:
            print("⚠ No trained Nascens model found. Using pretrained base.")
            self.nascens = NascensAgent(model_size="small")

        # Register callback for messages to sponsor
        self.messaging.register_callback("sponsor", self._on_nascens_message)

        self.running = False

    async def _on_nascens_message(self, message):
        """Callback when Nascens sends a message"""
        print(f"\n📨 New message from Nascens:")
        print(f"   {message.content}\n")

    async def send_to_nascens(self, message: str):
        """Send a message from sponsor to Nascens"""
        # Send via MCP
        await self.messaging.send_message(
            sender="sponsor",
            recipient="nascens",
            content=message
        )

        # Generate Nascens' response
        print("💭 Nascens is thinking...")

        # Format conversation history
        conversation = self.messaging.get_conversation("sponsor", "nascens", limit=10)
        history = [{"role": msg.sender, "content": msg.content} for msg in conversation]

        # Get response from Nascens
        response = self.nascens.chat(message, role="sponsor")

        # Send response back
        await self.messaging.send_message(
            sender="nascens",
            recipient="sponsor",
            content=response
        )

        print(f"\n🤖 Nascens: {response}\n")

    def view_conversation_history(self, limit: int = 20):
        """View conversation history with Nascens"""
        conversation = self.messaging.get_conversation("sponsor", "nascens", limit=limit)

        if not conversation:
            print("No conversation history yet.")
            return

        print(f"\n{'='*60}")
        print(f"CONVERSATION HISTORY (last {len(conversation)} messages)")
        print(f"{'='*60}\n")

        for msg in conversation:
            sender = "You" if msg.sender == "sponsor" else "Nascens"
            print(f"{sender}: {msg.content}")
            print()

    def view_nascens_info(self):
        """View information about Nascens"""
        info = self.nascens.get_model_info()

        print(f"\n{'='*60}")
        print("NASCENS STATUS")
        print(f"{'='*60}\n")

        for key, value in info.items():
            print(f"{key.replace('_', ' ').title()}: {value}")

        # Queue status
        queue_size = self.messaging.get_queue_size("sponsor")
        print(f"\nUnread Messages: {queue_size}")
        print()

    async def interactive_mode(self):
        """Start interactive chat mode"""
        self.running = True

        print(f"\n{'='*60}")
        print("SPONSOR INTERFACE - Interactive Mode")
        print(f"{'='*60}")
        print("\nCommands:")
        print("  /history  - View conversation history")
        print("  /info     - View Nascens information")
        print("  /clear    - Clear conversation history")
        print("  /quit     - Exit")
        print("\nType your message and press Enter to chat with Nascens.")
        print(f"{'='*60}\n")

        while self.running:
            try:
                # Get user input
                user_input = input("You: ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith("/"):
                    await self._handle_command(user_input)
                    continue

                # Send message to Nascens
                await self.send_to_nascens(user_input)

            except KeyboardInterrupt:
                print("\n\nExiting...")
                self.running = False
                break
            except Exception as e:
                print(f"\n❌ Error: {e}\n")

    async def _handle_command(self, command: str):
        """Handle CLI commands"""
        cmd = command.lower()

        if cmd == "/quit" or cmd == "/exit":
            self.running = False
            print("\nGoodbye!")

        elif cmd == "/history":
            self.view_conversation_history()

        elif cmd == "/info":
            self.view_nascens_info()

        elif cmd == "/clear":
            self.nascens.reset_conversation()
            print("\n✓ Conversation history cleared.\n")

        elif cmd == "/help":
            print("\nAvailable commands:")
            print("  /history  - View conversation history")
            print("  /info     - View Nascens information")
            print("  /clear    - Clear conversation history")
            print("  /help     - Show this help")
            print("  /quit     - Exit\n")

        else:
            print(f"\n❌ Unknown command: {command}")
            print("Type /help for available commands.\n")


async def main():
    """Main entry point for sponsor CLI"""
    import argparse

    parser = argparse.ArgumentParser(description="Sponsor Interface CLI")
    parser.add_argument(
        "--model",
        type=Path,
        help="Path to trained Nascens model"
    )
    parser.add_argument(
        "--logs",
        type=Path,
        default=Path("logs"),
        help="Logs directory"
    )

    args = parser.parse_args()

    # Create CLI
    cli = SponsorCLI(
        nascens_model_path=args.model,
        logs_dir=args.logs
    )

    # Start interactive mode
    await cli.interactive_mode()


if __name__ == "__main__":
    asyncio.run(main())
