# AI Code Translator

Translate code between programming languages using AI. Supports Python, JavaScript, TypeScript, Go, Rust, Java, and C++.

## Features

- **Multi-language support** — 7 languages with auto-detection
- **Single file & batch mode** — translate one file or entire directories
- **Idiomatic output** — generates natural, idiomatic code for target language
- **Preserves logic** — maintains functionality, error handling, and comments
- **Any AI backend** — works with OpenAI, MiMo, DeepSeek, or any compatible API

## Installation

```bash
pip install requests
```

## Setup

```bash
export AI_API_URL="https://api.xiaomimimo.com/v1"
export AI_API_KEY="your-key"
export AI_MODEL="mimo-v2.5-pro"
```

## Usage

```bash
# Translate single file
python3 translator.py app.py --target javascript
python3 translator.py server.js --target python --output server.py

# Batch translate directory
python3 translator.py src/ --target go --source python --batch

# Auto-detect source language
python3 translator.py utils.rs --target python

# Dry run (preview)
python3 translator.py project/ --target typescript --source python --batch --dry-run
```

## Supported Languages

| Language | Extension | Alias |
|----------|-----------|-------|
| Python | .py | py |
| JavaScript | .js | js |
| TypeScript | .ts | ts |
| Go | .go | go |
| Rust | .rs | rs |
| Java | .java | java |
| C++ | .cpp | cpp |

## How It Works

1. Reads source code file(s)
2. Auto-detects source language (or uses --source flag)
3. Sends to AI with translation prompt + idiomatic guidelines
4. Outputs translated code with proper file extension

## Project Structure

```
ai-code-translator/
├── translator.py    ← Main CLI tool
├── detector.py      ← Language auto-detection
├── README.md
└── index.html       ← Live demo page
```
