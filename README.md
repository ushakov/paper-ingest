# Paper Ingest

A Python tool for generating short notes based on academic papers with AI. The goal of these notes is to be readable faster than you can skim though the paper itself,
so you can get the most important details. It also proved useful to have this note in mind when reading the paper to have the big picture in mind.

# Summary markdown file includes:
- What the paper does
- How they do it
- Relevant numbers, models, and metrics
- Examples from the paper
- Relevant images

## Features

- **PDF Processing**: Converts PDF papers to text and extracts images using [marker-pdf](https://github.com/VikParuchuri/marker)
- **AI Summarization**: Generates structured summaries using LLMs via OpenRouter (defaults to Gemini 2.5 Pro)
- **Smart Filename Generation**: Uses AI to suggest descriptive filenames based on paper content
- **Organized Output**: Creates dated, organized directories with:
  - Full extracted text
  - AI-generated summary
  - Original PDF (if downloaded)
  - Extracted images from the paper
- **Flexible Input**: Accepts both local PDF files and URLs (including arXiv links)

## Requirements

- Python 3.12+
- OpenRouter API key (set as `OPENROUTER_API_KEY` environment variable)

## Installation

This project uses `uv` for dependency management. Install dependencies with:

```bash
uv sync
```

## Usage

### Basic Usage

Process a paper from a URL:

```bash
uv run python ingest.py https://arxiv.org/pdf/2301.00001.pdf
```

Process a local PDF file:

```bash
uv run python ingest.py /path/to/paper.pdf
```

### Options

- `--out` / `-o`: Specify output directory (default: `/home/ushakov/ObsidianVault/papers/ingest`)
- `--lang`: Specify output language (default: English)

Example with custom output directory and language:

```bash
uv run python ingest.py https://arxiv.org/pdf/2301.00001.pdf --out ./papers --lang French
```

### Environment Variables

- `OPENROUTER_API_KEY`: Required. Your OpenRouter API key for accessing LLM models.

## Output Structure

The tool creates a dated directory structure:

```
output_dir/
└── YYYY-MM-DD-N Paper Title/
    ├── full-text.md          # Complete extracted text
    ├── Paper Title.md        # AI-generated summary
    ├── paper.pdf             # Original PDF (if downloaded)
    └── image_*.png           # Extracted images from the paper
```

## How It Works

1. **Download/Read**: If a URL is provided, downloads the PDF; otherwise reads from local path
2. **Convert**: Uses marker-pdf to extract text and images from the PDF
3. **Summarize**: Sends extracted text to an LLM (Gemini 2.5 Pro) to generate a structured summary
4. **Name**: Uses an LLM (Gemini 2.5 Flash Lite) to suggest a descriptive filename
5. **Organize**: Creates a dated directory and saves all outputs

## Dependencies

- `llama-index`: LLM integration framework
- `llama-index-llms-openai-like`: OpenAI-compatible LLM interface
- `marker-pdf`: PDF to text/image conversion
- `pathvalidate`: Filename sanitization
- `pydantic-settings`: Configuration management

## License

MIT

