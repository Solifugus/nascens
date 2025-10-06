"""
Text Library for Nascens Education

A system to include essays, books, and other educational texts in training.
Texts are processed into training examples with trainer-led discussions.
"""

import os
import asyncio
from pathlib import Path
from typing import List, Dict, Optional
from dataclasses import dataclass
from openai import AsyncOpenAI


@dataclass
class TextDocument:
    """A document in the text library"""
    title: str
    author: Optional[str]
    content: str
    category: str  # essay, story, philosophy, science, etc.
    source_file: Path


class TextLibrary:
    """
    Manages a library of texts for Nascens' education.

    Texts are stored in data/texts/ and organized by category.
    Each text is processed into training examples with discussion.
    """

    def __init__(
        self,
        library_path: Path = Path("data/texts"),
        openai_api_key: Optional[str] = None
    ):
        self.library_path = library_path
        self.library_path.mkdir(parents=True, exist_ok=True)

        # Initialize OpenAI client
        api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if api_key:
            self.client = AsyncOpenAI(api_key=api_key)
        else:
            self.client = None

        # Create category directories
        self.categories = [
            "essays",
            "philosophy",
            "science",
            "history",
            "literature",
            "ethics",
            "technology",
            "general"
        ]

        for category in self.categories:
            (self.library_path / category).mkdir(exist_ok=True)

    def scan_library(self) -> List[TextDocument]:
        """Scan library for all text documents"""
        documents = []

        for category in self.categories:
            category_path = self.library_path / category
            if not category_path.exists():
                continue

            for file_path in category_path.glob("*.txt"):
                try:
                    content = file_path.read_text(encoding="utf-8")

                    # Extract title and author from first lines if present
                    lines = content.split('\n')
                    title = lines[0].strip() if lines else file_path.stem
                    author = None

                    # Check for "by Author Name" pattern
                    if len(lines) > 1 and lines[1].lower().startswith("by "):
                        author = lines[1][3:].strip()
                        content = '\n'.join(lines[2:]).strip()
                    else:
                        content = '\n'.join(lines[1:]).strip() if len(lines) > 1 else content

                    documents.append(TextDocument(
                        title=title,
                        author=author,
                        content=content,
                        category=category,
                        source_file=file_path
                    ))

                except Exception as e:
                    print(f"⚠️  Error reading {file_path}: {e}")

        return documents

    async def process_text_to_training(
        self,
        document: TextDocument,
        chunk_size: int = 2000
    ) -> List[Dict]:
        """
        Process a text document into training examples.

        For long texts, breaks into chunks and creates discussions.

        Args:
            document: Text document to process
            chunk_size: Maximum characters per chunk

        Returns:
            List of training examples
        """
        if not self.client:
            print("⚠️  OpenAI API key not set, cannot process texts")
            return []

        training_examples = []

        # Split into chunks if needed
        chunks = self._split_text(document.content, chunk_size)

        for i, chunk in enumerate(chunks):
            chunk_num = i + 1
            total_chunks = len(chunks)

            print(f"  Processing {document.title} ({chunk_num}/{total_chunks})...")

            example = await self._create_text_discussion(
                title=document.title,
                author=document.author,
                category=document.category,
                text_chunk=chunk,
                chunk_num=chunk_num,
                total_chunks=total_chunks
            )

            training_examples.append(example)

        return training_examples

    def _split_text(self, text: str, chunk_size: int) -> List[str]:
        """Split text into manageable chunks"""
        if len(text) <= chunk_size:
            return [text]

        chunks = []
        paragraphs = text.split('\n\n')
        current_chunk = []
        current_size = 0

        for para in paragraphs:
            para_size = len(para)

            if current_size + para_size > chunk_size and current_chunk:
                # Save current chunk
                chunks.append('\n\n'.join(current_chunk))
                current_chunk = [para]
                current_size = para_size
            else:
                current_chunk.append(para)
                current_size += para_size

        if current_chunk:
            chunks.append('\n\n'.join(current_chunk))

        return chunks

    async def _create_text_discussion(
        self,
        title: str,
        author: Optional[str],
        category: str,
        text_chunk: str,
        chunk_num: int,
        total_chunks: int
    ) -> Dict:
        """Create a training example from a text chunk"""

        system_prompt = f"""You are the Trainer guiding Nascens through reading and understanding texts.

Create a learning session where:
1. Trainer presents the text to Nascens
2. Trainer and Nascens discuss key ideas
3. Nascens makes connections and asks questions
4. Discussion includes critical thinking
5. Relate to Golden Rule when appropriate

Text Info:
- Title: {title}
- Author: {author or "Unknown"}
- Category: {category}
- Part: {chunk_num} of {total_chunks}

Requirements:
- Start with Trainer introducing the text
- Include the text content (use excerpt if very long)
- 5-8 message exchanges discussing the text
- Nascens should show curiosity and understanding
- Connect ideas to previous learning when relevant

Return JSON with structure:
{{
  "text_excerpt": "The actual text content or key excerpt",
  "discussion": [
    {{"role": "trainer", "content": "..."}},
    {{"role": "nascens", "content": "..."}}
  ]
}}"""

        try:
            response = await self.client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Text content:\n\n{text_chunk}"}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )

            import json
            result = json.loads(response.choices[0].message.content)

            # Build messages
            messages = [
                {
                    "role": "trainer",
                    "content": f"Today we're reading from '{title}'{f' by {author}' if author else ''}. "
                               f"This is a text about {category}.\n\n{result.get('text_excerpt', text_chunk[:500])}..."
                }
            ]
            messages.extend(result.get("discussion", []))

            return {
                "messages": messages,
                "metadata": {
                    "stage": 1,
                    "type": "text_reading",
                    "title": title,
                    "author": author,
                    "category": category,
                    "chunk": f"{chunk_num}/{total_chunks}",
                    "golden_rule_moment": "golden rule" in str(messages).lower()
                }
            }

        except Exception as e:
            print(f"  Error processing text: {e}")
            # Return a basic fallback
            return {
                "messages": [
                    {
                        "role": "trainer",
                        "content": f"Let's read from '{title}': {text_chunk[:500]}..."
                    },
                    {
                        "role": "nascens",
                        "content": "This is interesting. I'd like to understand more about these ideas."
                    }
                ],
                "metadata": {
                    "stage": 1,
                    "type": "text_reading",
                    "title": title,
                    "category": category,
                    "error": str(e)
                }
            }

    async def process_all_texts(self) -> List[Dict]:
        """Process all texts in library to training examples"""
        documents = self.scan_library()

        if not documents:
            print("📚 No texts found in library")
            return []

        print(f"\n📚 Processing {len(documents)} texts from library...")

        all_examples = []

        for doc in documents:
            examples = await self.process_text_to_training(doc)
            all_examples.extend(examples)

        print(f"✓ Generated {len(all_examples)} training examples from texts")

        return all_examples

    def get_training_examples(self) -> List[Dict]:
        """
        Get training examples from text library (synchronous wrapper).

        Returns empty list if no API key or no texts.
        """
        if not self.client:
            return []

        documents = self.scan_library()
        if not documents:
            return []

        # For now, return empty - async processing needs to be called differently
        # TODO: Process texts in the async context
        print("  ⚠️  Text processing requires async context - skipping for now")
        print("  Run './nascens texts process' separately to test text processing")
        return []

    def add_text(
        self,
        title: str,
        content: str,
        category: str = "general",
        author: Optional[str] = None
    ) -> Path:
        """
        Add a new text to the library.

        Args:
            title: Text title
            content: Text content
            category: Category (essays, philosophy, etc.)
            author: Author name (optional)

        Returns:
            Path to created file
        """
        # Create filename from title
        filename = "".join(c if c.isalnum() or c in (' ', '-') else '_' for c in title)
        filename = filename.replace(' ', '_').lower() + '.txt'

        # Create file path
        file_path = self.library_path / category / filename

        # Write file
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(f"{title}\n")
            if author:
                f.write(f"by {author}\n")
            f.write("\n")
            f.write(content)

        print(f"✓ Added text: {title} → {file_path}")

        return file_path

    def create_readme(self):
        """Create README for text library"""
        readme_path = self.library_path / "README.md"

        readme_content = """# Nascens Text Library

This directory contains texts for Nascens' education. Texts are organized by category and processed into training examples with trainer-led discussions.

## Directory Structure

```
texts/
├── essays/        - Opinion pieces and essays
├── philosophy/    - Philosophical writings
├── science/       - Scientific texts
├── history/       - Historical documents
├── literature/    - Literary works (excerpts)
├── ethics/        - Ethical discussions
├── technology/    - Technology and AI topics
└── general/       - General interest texts
```

## Adding Texts

### Format
Each text file should be a `.txt` file with this format:

```
Title of the Text
by Author Name

The actual content of the text starts here.
It can be multiple paragraphs...
```

The first line is the title, optional second line starts with "by " for author.

### Categories
Place files in the appropriate category subdirectory.

### File Naming
Use descriptive names like:
- `the_golden_rule_across_cultures.txt`
- `introduction_to_ai_ethics.txt`
- `letter_from_birmingham_jail.txt`

### Length
Texts can be any length - long texts are automatically split into chunks for processing.

## Example Texts to Include

### Philosophy
- Excerpts from Plato, Aristotle
- Modern philosophy essays
- Ethical frameworks

### Science
- Scientific method
- Evolution
- Cosmology basics

### Ethics
- Golden Rule discussions
- Moral philosophy
- AI ethics

### History
- Historical documents
- Primary sources
- Cultural history

### Literature
- Fables with morals
- Short stories
- Poetry with meaning

## Processing

When training runs with text library enabled:
1. All texts are scanned
2. Each text is processed into training examples
3. Trainer guides Nascens through reading
4. Discussion explores key ideas
5. Connections made to other concepts

Texts become part of the training dataset automatically.
"""

        readme_path.write_text(readme_content)
        print(f"✓ Created README at {readme_path}")


# Command-line interface
async def main():
    import argparse

    parser = argparse.ArgumentParser(description="Nascens Text Library Manager")

    parser.add_argument("command", choices=["scan", "process", "add", "init"],
                       help="Command to execute")

    # For 'add' command
    parser.add_argument("--title", help="Text title")
    parser.add_argument("--author", help="Text author")
    parser.add_argument("--category", default="general", help="Text category")
    parser.add_argument("--file", type=Path, help="File to import")
    parser.add_argument("--content", help="Text content (for short texts)")

    args = parser.parse_args()

    library = TextLibrary()

    if args.command == "init":
        print("Initializing text library...")
        library.create_readme()
        print("\n✓ Text library initialized!")
        print(f"\nAdd texts to: {library.library_path}")
        print("See README.md for format and examples")

    elif args.command == "scan":
        documents = library.scan_library()
        print(f"\n📚 Found {len(documents)} texts:\n")
        for doc in documents:
            print(f"  [{doc.category}] {doc.title}")
            if doc.author:
                print(f"           by {doc.author}")
            print(f"           {len(doc.content)} characters")
            print()

    elif args.command == "process":
        examples = await library.process_all_texts()
        print(f"\n✓ Generated {len(examples)} training examples")

    elif args.command == "add":
        if not args.title:
            print("Error: --title required for 'add' command")
            return

        if args.file:
            content = args.file.read_text()
        elif args.content:
            content = args.content
        else:
            print("Error: either --file or --content required")
            return

        library.add_text(
            title=args.title,
            content=content,
            category=args.category,
            author=args.author
        )


if __name__ == "__main__":
    asyncio.run(main())
