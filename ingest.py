import logging
import os
import shutil
from pathlib import Path
from typing import Optional
import mimetypes  # Used to determine file extension from MIME type

from pathvalidate import sanitize_filename

from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.output import text_from_rendered

from pydantic import Field
from pydantic_settings import (
    BaseSettings,
    CliPositionalArg,
)

from llama_index.llms.openai_like import OpenAILike

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Settings(BaseSettings, cli_parse_args=True):
    paper_uri: CliPositionalArg[str] = Field(description="URL or filename of the paper to ingest")
    output_dir: Optional[str] = Field(description="Directory to write the output files to", default="/home/ushakov/ObsidianVault/papers", alias='out')


def convert_pdf(filepath: str):
    converter = PdfConverter(
        artifact_dict=create_model_dict(),
    )
    rendered = converter(filepath)
    text, _, images = text_from_rendered(rendered)
    return text, images


SUMMARY_PROMPT = """
<paper>
{text}
</paper>

Read this paper and write concise summary:
- start with the title of the paper, as h1 header
- in the first section, describe what they do
- in the next, describe how they do it
- in the third one, list all relevant numbers, models used etc
- in the fourth one, provide some actual examples if you can

The output should be in markdown format. Include the most relevant images.
"""


def create_summary(paper: str):
    llm = OpenAILike(model="google/gemini-2.5-pro", api_base="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))
    response = llm.complete(SUMMARY_PROMPT.format(text=paper))
    return response.text


PLACEMENT_PROMPT = """
You are an world-class archivist. You are given a summary of a paper:

<summary>
{summary}
</summary>

Suggest a filename to store the paper.
The filename should be a short, descriptive name that captures the main idea of the paper, it should be based on the title of the paper.
The filename should be a valid filename for a file system, no "/" or ":" symbols, no punctuation, no extension. Spaces are allowed.

Output the filename only, no other text.
"""

def suggest_filename(summary: str):
    llm = OpenAILike(model="google/gemini-2.5-flash", api_base="https://openrouter.ai/api/v1", api_key=os.getenv("OPENROUTER_API_KEY"))
    response = llm.complete(PLACEMENT_PROMPT.format(summary=summary))
    return response.text


def create_output_dir(output_dir: Path) -> Path:
    add_num = 1
    current_dir = output_dir
    while True:
        try:
            current_dir.mkdir(parents=True, exist_ok=False)
            return current_dir
        except FileExistsError:
            current_dir = output_dir.parent / (output_dir.name + f"_{add_num}")
            add_num += 1

def main(settings: Settings):
    if Path(settings.paper_uri).exists():
        input_fname = settings.paper_uri
        move_to_output_dir = False
    else:
        import requests
        response = requests.get(settings.paper_uri)
        response.raise_for_status()

        # Guess file extension from MIME type (defaults to ".pdf" if unknown)
        content_type = response.headers.get("Content-Type", "").split(";")[0].strip()
        guessed_ext = mimetypes.guess_extension(content_type) or ".pdf"
        input_fname = f"paper{guessed_ext}"

        with open(input_fname, "wb") as f:
            f.write(response.content)
        move_to_output_dir = True

    logger.info(f"Converting {input_fname}")
    text, images = convert_pdf(input_fname)

    logger.info(f"Creating summary")
    summary = create_summary(text)

    logger.info(f"Suggesting filename")
    paper_fname = suggest_filename(summary)
    paper_fname = sanitize_filename(paper_fname)

    if settings.output_dir is None:
        output_dir = Path.cwd()
    else:
        output_dir = Path(settings.output_dir)
    output_dir = output_dir / paper_fname
    logger.info(f"Creating output directory: {output_dir}")
    output_dir = create_output_dir(output_dir)

    with open(output_dir / "full-text.md", "w") as f:
        f.write(text)

    if move_to_output_dir:
        shutil.move(input_fname, output_dir / Path(input_fname).name)

    with open(output_dir / (paper_fname + ".md"), "w") as f:
        if settings.paper_uri.startswith("http"):
            f.write(f"---\nurl: {settings.paper_uri}\n---\n\n")
        f.write(summary)

    for fname, image in images.items():
        with open(output_dir / fname, "wb") as f:
            image.save(f)


if __name__ == "__main__":
    settings = Settings()
    main(settings)
