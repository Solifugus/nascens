"""
Messaging MCP - Message passing between Nascens, Trainer, and Sponsor

This MCP tool enables communication between the three participants:
- Nascens (the agent being trained)
- Trainer (OpenAI-powered teaching agent)
- Sponsor (human overseer)
"""

import json
import asyncio
from datetime import datetime
from typing import Literal, Optional, Dict, List, Callable
from pathlib import Path
from dataclasses import dataclass, asdict


@dataclass
class Message:
    """Represents a message in the system"""
    sender: Literal["nascens", "trainer", "sponsor"]
    recipient: Literal["nascens", "trainer", "sponsor"]
    content: str
    timestamp: str
    message_id: str
    in_response_to: Optional[str] = None
    metadata: Optional[Dict] = None

    def to_dict(self) -> Dict:
        return asdict(self)


class MessagingMCP:
    """
    MCP tool for message passing between system participants.

    Architecture:
    - Each participant has a message queue (file-based for simplicity)
    - Messages are persisted to logs for training data
    - Callbacks allow real-time notification of new messages
    """

    def __init__(self, logs_dir: Path = Path("logs")):
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(exist_ok=True)

        # Message queues (in-memory + file-backed)
        self.queues = {
            "nascens": [],
            "trainer": [],
            "sponsor": []
        }

        # Callbacks for real-time notifications
        self.callbacks: Dict[str, List[Callable]] = {
            "nascens": [],
            "trainer": [],
            "sponsor": []
        }

        # Load existing messages from logs
        self._load_message_history()

        # Message counter for IDs
        self.message_counter = 0

    def _load_message_history(self):
        """Load message history from logs"""
        history_file = self.logs_dir / "message_history.jsonl"
        if history_file.exists():
            with open(history_file, 'r') as f:
                for line in f:
                    if line.strip():
                        msg_data = json.loads(line)
                        # Count for ID generation
                        self.message_counter = max(
                            self.message_counter,
                            int(msg_data.get("message_id", "msg_0").split("_")[1]) + 1
                        )

    def _save_message(self, message: Message):
        """Persist message to log file"""
        history_file = self.logs_dir / "message_history.jsonl"
        with open(history_file, 'a') as f:
            f.write(json.dumps(message.to_dict()) + '\n')

    def _generate_message_id(self) -> str:
        """Generate unique message ID"""
        msg_id = f"msg_{self.message_counter}"
        self.message_counter += 1
        return msg_id

    async def send_message(
        self,
        sender: Literal["nascens", "trainer", "sponsor"],
        recipient: Literal["nascens", "trainer", "sponsor"],
        content: str,
        in_response_to: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Message:
        """
        Send a message from one participant to another.

        Args:
            sender: Who is sending the message
            recipient: Who should receive the message
            content: The message content
            in_response_to: Optional ID of message being replied to
            metadata: Optional additional data

        Returns:
            The created Message object
        """
        message = Message(
            sender=sender,
            recipient=recipient,
            content=content,
            timestamp=datetime.now().isoformat(),
            message_id=self._generate_message_id(),
            in_response_to=in_response_to,
            metadata=metadata or {}
        )

        # Add to recipient's queue
        self.queues[recipient].append(message)

        # Persist to log
        self._save_message(message)

        # Notify callbacks
        for callback in self.callbacks[recipient]:
            await callback(message)

        return message

    def get_messages(
        self,
        recipient: Literal["nascens", "trainer", "sponsor"],
        unread_only: bool = False,
        limit: Optional[int] = None
    ) -> List[Message]:
        """
        Retrieve messages for a recipient.

        Args:
            recipient: Who to get messages for
            unread_only: Only return unread messages (removes from queue)
            limit: Maximum number of messages to return

        Returns:
            List of Message objects
        """
        if unread_only:
            # Pop messages from queue
            messages = self.queues[recipient][:limit] if limit else self.queues[recipient]
            self.queues[recipient] = self.queues[recipient][limit:] if limit else []
            return messages
        else:
            # Just peek at messages
            return self.queues[recipient][:limit] if limit else self.queues[recipient]

    def register_callback(
        self,
        recipient: Literal["nascens", "trainer", "sponsor"],
        callback: Callable[[Message], None]
    ):
        """
        Register a callback to be notified of new messages.

        Args:
            recipient: Who to register callback for
            callback: Async function to call with new Message
        """
        self.callbacks[recipient].append(callback)

    def get_conversation(
        self,
        participant1: str,
        participant2: str,
        limit: Optional[int] = None
    ) -> List[Message]:
        """
        Get conversation history between two participants.

        Args:
            participant1: First participant
            participant2: Second participant
            limit: Maximum number of messages

        Returns:
            List of messages in chronological order
        """
        history_file = self.logs_dir / "message_history.jsonl"
        messages = []

        if history_file.exists():
            with open(history_file, 'r') as f:
                for line in f:
                    if line.strip():
                        msg_data = json.loads(line)
                        # Check if message is between these two participants
                        if (
                            (msg_data["sender"] == participant1 and msg_data["recipient"] == participant2) or
                            (msg_data["sender"] == participant2 and msg_data["recipient"] == participant1)
                        ):
                            messages.append(Message(**msg_data))

        # Sort by timestamp and apply limit
        messages.sort(key=lambda m: m.timestamp)
        return messages[-limit:] if limit else messages

    def clear_queue(self, recipient: Literal["nascens", "trainer", "sponsor"]):
        """Clear message queue for a recipient"""
        self.queues[recipient] = []

    def get_queue_size(self, recipient: Literal["nascens", "trainer", "sponsor"]) -> int:
        """Get number of unread messages for a recipient"""
        return len(self.queues[recipient])


# Example usage
if __name__ == "__main__":
    async def example():
        mcp = MessagingMCP()

        # Sponsor sends message to Nascens
        await mcp.send_message(
            sender="sponsor",
            recipient="nascens",
            content="Hello Nascens! How are you today?"
        )

        # Nascens reads message
        messages = mcp.get_messages("nascens", unread_only=True)
        print(f"Nascens received: {messages[0].content}")

        # Nascens replies
        await mcp.send_message(
            sender="nascens",
            recipient="sponsor",
            content="Hello, sponsor! I'm learning and growing. Thank you for asking.",
            in_response_to=messages[0].message_id
        )

        # Get conversation history
        conversation = mcp.get_conversation("nascens", "sponsor")
        print(f"\nConversation history ({len(conversation)} messages):")
        for msg in conversation:
            print(f"  {msg.sender} -> {msg.recipient}: {msg.content}")

    asyncio.run(example())
