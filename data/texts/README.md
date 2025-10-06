# Nascens Text Library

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
