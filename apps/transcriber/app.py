import os
import whisper
import gradio as gr
from openai import OpenAI

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
model = whisper.load_model("medium")


def translate_text(text: str, target_lang: str) -> str:
    if not text or not text.strip():
        return ""

    if target_lang == "none":
        return ""

    prompt = f"Translate the following text to {target_lang}:\n\n{text}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional translator. Preserve meaning, tone, and formatting where possible."},
            {"role": "user", "content": prompt},
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()


def read_text_file(text_file) -> str:
    if text_file is None:
        return ""

    path = text_file.name
    _, ext = os.path.splitext(path.lower())

    if ext not in [".txt", ".md", ".csv", ".log"]:
        raise ValueError("Unsupported text file format. Use .txt, .md, .csv, or .log")

    with open(path, "r", encoding="utf-8", errors="replace") as f:
        return f.read().strip()


def process_input(media_file, text_file, text_input, language, translate_to):
    source_text = ""

    # Priority 1: media transcription
    if media_file is not None:
        media_path = media_file.name
        result = model.transcribe(
            media_path,
            language=None if language == "auto" else language
        )
        source_text = result["text"].strip()

    # Priority 2: text file
    elif text_file is not None:
        source_text = read_text_file(text_file)

    # Priority 3: pasted text
    elif text_input and text_input.strip():
        source_text = text_input.strip()

    else:
        raise gr.Error("Please upload a media file, upload a text file, or paste text.")

    translation = translate_text(source_text, translate_to)

    return source_text, translation


demo = gr.Interface(
    fn=process_input,
    inputs=[
        gr.File(label="Media file (audio/video)"),
        gr.File(label="Text file (.txt, .md, .csv, .log)"),
        gr.Textbox(label="Text input", lines=10, placeholder="Paste text here if you want translation without transcription"),
        gr.Dropdown(
            ["auto", "es", "ru", "en", "pl"],
            value="auto",
            label="Source language"
        ),
        gr.Dropdown(
            ["none", "en", "ru", "es", "pl"],
            value="none",
            label="Translate to"
        ),
    ],
    outputs=[
        gr.Textbox(label="Transcript / Source text", lines=15),
        gr.Textbox(label="Translation", lines=15),
    ],
    title="Scribe",
    description="Upload audio/video for transcription, or upload/paste text for translation."
)

demo.launch(server_name="0.0.0.0", server_port=7860)