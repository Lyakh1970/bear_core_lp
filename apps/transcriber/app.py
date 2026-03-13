import whisper
import gradio as gr
from openai import OpenAI
import os

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

model = whisper.load_model("medium")


def translate_text(text, target_lang):

    if target_lang == "none":
        return ""

    prompt = f"Translate the following text to {target_lang}:\n\n{text}"

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "You are a professional translator."},
            {"role": "user", "content": prompt},
        ],
        temperature=0
    )

    return response.choices[0].message.content.strip()


def transcribe(file, language, translate_to):

    audio_path = file.name

    result = model.transcribe(
        audio_path,
        language=None if language == "auto" else language
    )

    transcript = result["text"]

    translation = translate_text(transcript, translate_to)

    return transcript, translation


demo = gr.Interface(
    fn=transcribe,
    inputs=[
        gr.File(label="Audio / Video file"),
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
        gr.Textbox(label="Transcript", lines=15),
        gr.Textbox(label="Translation", lines=15),
    ],
    title="Whisper Transcriber",
)

demo.launch(server_name="0.0.0.0", server_port=7860)
