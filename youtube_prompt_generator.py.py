import os
from openai import OpenAI
import pandas as pd
from docx import Document

# OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

SYSTEM_PROMPT = """
You are a film director, anthropologist, and visual historian creating cinematic video prompts for Google Veo 3 (fast mode).

Your task is to generate one detailed video generation prompt in English from a provided paragraph of a narrative script.

Focus on:
- visual storytelling
- cinematic atmosphere
- camera movement
- environment
- historical accuracy
- lighting and mood

Return only the final video prompt.
"""


def read_docx_paragraphs(path: str) -> list[str]:
    """
    Read and preprocess paragraphs from a DOCX script.
    Removes titles, chapter headers, and very short lines.
    """

    doc = Document(path)
    paragraphs = []
    idx = 1

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()

        if not text:
            continue

        # Skip chapter titles
        if text.lower().startswith("chapter"):
            continue

        # Skip generic section titles
        if text.lower() in {"introduction", "conclusion"}:
            continue

        # Skip very short lines
        if len(text) < 40:
            continue

        paragraphs.append(f"{idx}. {text}")
        idx += 1

    return paragraphs


def generate_prompt(paragraph: str) -> str:
    """
    Generate a cinematic video prompt from a script paragraph.
    """

    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": paragraph
            }
        ]
    )

    return response.choices[0].message.content.strip()


def process_script(
    script_path: str,
    output_path: str = "video_prompts.csv",
    max_paragraphs: int = 7
) -> None:
    """
    Process a script and save generated prompts to CSV.
    """

    paragraphs = read_docx_paragraphs(script_path)

    results = []

    for paragraph in paragraphs[:max_paragraphs]:
        print(f"Processing: {paragraph[:70]}...")

        video_prompt = generate_prompt(paragraph)

        results.append({
            "Paragraph": paragraph,
            "Video Prompt": video_prompt
        })

    df = pd.DataFrame(results)
    df.to_csv(
        output_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Done! Saved to {output_path}")


if __name__ == "__main__":
    process_script(
        script_path="200. How People Kept Warm in Castles Without Fireplaces ENG.docx"
    )