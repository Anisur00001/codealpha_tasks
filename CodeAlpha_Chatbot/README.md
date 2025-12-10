# FAQ Chatbot System

A natural language processing chatbot that matches user questions with relevant answers from a predefined FAQ database using SpaCy, TF-IDF vectorization, and cosine similarity.

## Features

- **Natural Language Processing**: Uses SpaCy for advanced text preprocessing including tokenization, lemmatization, and stopword removal
- **Intelligent Matching**: TF-IDF vectorization with cosine similarity for accurate question matching
- **Interactive CLI**: Color-coded command-line interface with conversation history
- **Configurable Threshold**: Adjustable confidence threshold for match quality control
- **Comprehensive Testing**: 70+ tests including property-based testing with Hypothesis
- **Modular Architecture**: Clean separation of concerns with well-defined component interfaces

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Steps

1. **Clone or download the project**

2. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

3. **Download the SpaCy English language model:**
```bash
python setup_spacy.py
```

Or manually:
```bash
python -m spacy download en_core_web_sm
```

## Usage

### Basic Usage

Run the chatbot with default settings:
```bash
python main.py
```

This will:
- Load FAQs from `data/sample_faqs.json`
- Use a similarity threshold of 0.3
- Start an interactive chat session

### Command-Line Options

```bash
python main.py [OPTIONS]
```

**Options:**
- `--faq-file PATH` - Path to FAQ JSON file (default: `data/sample_faqs.json`)
- `--threshold FLOAT` - Similarity threshold 0.0-1.0 (default: 0.3)
- `--model NAME` - SpaCy model to use (default: `en_core_web_sm`)
- `--help` - Show help message

**Examples:**
```bash
# Use custom FAQ file
python main.py --faq-file data/custom_faqs.json

# Adjust similarity threshold
python main.py --threshold 0.5

# Combine options
python main.py --faq-file data/custom_faqs.json --threshold 0.4
```

### Interactive Commands

Once the chatbot is running:
- Type your question and press Enter
- Type `help` for assistance
- Type `quit` or `exit` to end the session
- Press `Ctrl+C` to exit at any time

## Creating Custom FAQ Files

FAQ files should be in JSON format with the following structure:

```json
[
  {
    "id": 1,
    "question": "What are your business hours?",
    "answer": "We are open Monday-Friday, 9 AM to 5 PM."
  },
  {
    "id": 2,
    "question": "How do I reset my password?",
    "answer": "Click 'Forgot Password' on the login page."
  }
]
```

**Requirements:**
- Each entry must have a unique `id`
- Both `question` and `answer` fields are required
- Questions and answers must be non-empty strings

## Project Structure

```
faq-chatbot/
├── faq_chatbot/              # Main application package
│   ├── database/             # FAQ data loading and validation
│   │   ├── __init__.py
│   │   └── faq_database.py
│   ├── nlp/                  # Text preprocessing pipeline
│   │   ├── __init__.py
│   │   └── nlp_pipeline.py
│   ├── matcher/              # Similarity matching
│   │   ├── __init__.py
│   │   └── similarity_matcher.py
│   ├── controller/           # Chatbot orchestration
│   │   ├── __init__.py
│   │   └── faq_chatbot.py
│   └── interface/            # User interface (CLI)
│       ├── __init__.py
│       └── chat_interface.py
├── data/                     # FAQ data files
│   └── sample_faqs.json      # Sample FAQ dataset
├── tests/                    # Comprehensive test suite
│   ├── test_faq_database.py
│   ├── test_faq_database_properties.py
│   ├── test_nlp_pipeline.py
│   ├── test_nlp_pipeline_properties.py
│   ├── test_similarity_matcher.py
│   ├── test_similarity_matcher_properties.py
│   ├── test_faq_chatbot.py
│   ├── test_faq_chatbot_properties.py
│   ├── test_chat_interface.py
│   ├── test_chat_interface_properties.py
│   └── test_integration.py
├── main.py                   # Application entry point
├── requirements.txt          # Python dependencies
├── setup_spacy.py           # SpaCy model setup script
└── README.md                # This file
```

## Configuration

### Similarity Threshold

The threshold determines how confident the chatbot must be before returning an FAQ answer:

- **Lower threshold (0.1-0.3)**: More lenient, returns answers more often
- **Medium threshold (0.3-0.5)**: Balanced approach (recommended)
- **Higher threshold (0.5-0.9)**: Stricter, returns fallback message more often

Adjust based on your FAQ database size and question similarity.

### NLP Model

The default model `en_core_web_sm` is suitable for most use cases. For better accuracy with larger FAQ databases, consider:
- `en_core_web_md` - Medium model with word vectors
- `en_core_web_lg` - Large model with more word vectors

Install alternative models:
```bash
python -m spacy download en_core_web_md
```

Then use:
```bash
python main.py --model en_core_web_md
```

## Running Tests

### Run All Tests
```bash
pytest tests/
```

### Run Specific Test Categories
```bash
# Unit tests only (faster)
pytest tests/test_faq_database.py tests/test_nlp_pipeline.py tests/test_similarity_matcher.py tests/test_faq_chatbot.py tests/test_chat_interface.py

# Property-based tests only
pytest tests/test_*_properties.py

# Integration tests only
pytest tests/test_integration.py
```

### Run with Verbose Output
```bash
pytest tests/ -v
```

### Run with Coverage
```bash
pytest tests/ --cov=faq_chatbot --cov-report=html
```

## Architecture

The system follows a layered architecture:

```
┌─────────────────────────────────────┐
│       Chat Interface (CLI)          │
│   - User interaction                │
│   - Message display                 │
└──────────────┬──────────────────────┘
               │
┌──────────────▼──────────────────────┐
│      FAQ Chatbot Controller         │
│   - Orchestrates components         │
│   - Handles question-answer flow    │
└──────────────┬──────────────────────┘
               │
       ┌───────┴────────┐
       │                │
┌──────▼─────┐   ┌─────▼──────────┐
│ NLP        │   │  Similarity    │
│ Pipeline   │   │  Matcher       │
│ - SpaCy    │   │  - TF-IDF      │
│ - Cleaning │   │  - Cosine Sim  │
└──────┬─────┘   └─────┬──────────┘
       │               │
       └───────┬───────┘
               │
┌──────────────▼──────────────────────┐
│         FAQ Database                │
│   - JSON loading                    │
│   - Validation                      │
└─────────────────────────────────────┘
```

## How It Works

1. **FAQ Loading**: System loads and validates FAQ data from JSON file
2. **Preprocessing**: All FAQ questions are preprocessed (tokenization, lemmatization, stopword removal)
3. **Vectorization**: Questions are converted to TF-IDF vectors
4. **User Input**: User asks a question via CLI
5. **Question Processing**: User question is preprocessed using the same pipeline
6. **Similarity Matching**: System computes cosine similarity between user question and all FAQ questions
7. **Response**: Returns the best matching answer if confidence exceeds threshold, otherwise returns fallback message

## Troubleshooting

### SpaCy Model Not Found
```
Error: SpaCy model 'en_core_web_sm' not found
```
**Solution:** Run `python setup_spacy.py` or `python -m spacy download en_core_web_sm`

### FAQ File Not Found
```
Error: FAQ file not found: data/sample_faqs.json
```
**Solution:** Ensure the FAQ file exists at the specified path or use `--faq-file` to specify a different file

### Invalid JSON Format
```
Error loading FAQ data: Invalid JSON format
```
**Solution:** Validate your JSON file structure matches the required format (see "Creating Custom FAQ Files" section)

### No Good Matches
If the chatbot frequently returns "I couldn't find a good match":
- Lower the threshold: `python main.py --threshold 0.2`
- Add more FAQ entries covering similar questions
- Rephrase your questions to be more similar to FAQ questions

## Dependencies

- **spacy** (≥3.0): NLP processing
- **scikit-learn** (≥1.0): TF-IDF vectorization and cosine similarity
- **numpy** (≥1.20): Numerical operations
- **pytest** (≥7.0): Unit testing
- **hypothesis** (≥6.0): Property-based testing
- **colorama** (≥0.4): Colored terminal output

## Contributing

This project was built following spec-driven development methodology with comprehensive requirements, design documentation, and property-based testing.

## License

MIT
