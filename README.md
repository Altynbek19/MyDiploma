# MyDiploma

**NLP and Agentic AI for Students’ Diploma Defense**

MyDiploma is a Django prototype that helps a diploma defense committee prepare questions and review oral answers. It uses a thesis PDF and the student's presentation to draft two questions. The teacher reviews and approves the questions, then saves the final assessment of each answer.

## What you can do

- Create a defense session, upload a thesis PDF, extract its text, and search for excerpts by keyword.
- Record the presentation in the browser and transcribe the saved audio locally with Whisper.cpp. Review and edit the transcript before saving it.
- Generate two English draft questions with Ollama using the saved presentation transcript and matching thesis excerpts. Edit and approve both questions before recording answers.
- Read each approved question aloud in the browser, then record and transcribe a separate answer.
- Request an AI draft review based on the approved question and saved answer transcript.
- Save the teacher's scores and feedback for each answer. Open **Print / Save PDF** in the report to export the saved assessment.

### Answer rubric

| Criterion | What it measures |
| --- | --- |
| Relevance | Does the answer address the question? |
| Completeness | Does the answer cover all essential parts? |
| Reasoning | Does the answer support its points with an explanation or example? |

Each criterion is scored from **0 to 2**. A score of 0 means the criterion is absent, 1 means it is partially demonstrated, and 2 means it is fully demonstrated. The maximum is **6 points per answer**. The teacher saves the final scores. The printable report uses those saved scores and comments.

## How it works

| Component | Role |
| --- | --- |
| Django and SQLite | Manage defense sessions, transcripts, questions, and teacher reviews |
| HTML, CSS, and JavaScript | Provide the interface, browser audio recording, question playback, and report printing |
| pypdf | Extracts text from uploaded thesis PDFs |
| FFmpeg and Whisper.cpp | Convert browser recordings to WAV and transcribe English speech locally |
| Ollama and Qwen 2.5 7B | Generate question drafts and suggest rubric scores and feedback |

The question generator receives matching thesis excerpts and the presentation transcript. The AI review receives the approved question and the answer transcript. Django stores uploaded PDFs and recordings in the local `media/` directory.

## Local setup on macOS

The development setup uses Python 3.14, a browser with microphone access, Homebrew, and Ollama.

### 1. Clone the repository and install Python dependencies

```bash
git clone https://github.com/Altynbek19/MyDiploma.git
cd MyDiploma
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

If you already have the project locally, open its root directory and reuse your existing virtual environment.

### 2. Install the audio tools and download the Whisper model

```bash
brew install ffmpeg whisper.cpp
mkdir -p "$HOME/whisper-models"
curl -fL --retry 2 \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small.en.bin \
  -o "$HOME/whisper-models/ggml-small.en.bin"
command -v ffmpeg
command -v whisper-cli
```

The transcription code expects the English model at `~/whisper-models/ggml-small.en.bin`. Keep both command-line tools on the PATH of the Terminal session that runs Django.

### 3. Start Ollama and download the model

Install and open [Ollama for macOS](https://ollama.com/download/mac). In Terminal, run:

```bash
ollama pull qwen2.5:7b
ollama list
```

Keep Ollama running while using question generation or **Suggest AI Review**. Django sends those requests to `http://127.0.0.1:11434`.

### 4. Create the local Django key and start the server

Run the following from the project root:

```bash
if [ ! -f .env.local ]; then
  (umask 077; python -c 'import secrets; print("export DJANGO_SECRET_KEY=" + secrets.token_hex(32))' > .env.local)
fi

source .env.local
python manage.py migrate
python manage.py check
python manage.py runserver
```

Open [MyDiploma locally](http://127.0.0.1:8000/). In a new Terminal tab, activate `.venv` and run `source .env.local` before starting Django again. Keep `.env.local`, `db.sqlite3`, and `media/` on your machine.

## Demonstration walkthrough

1. Create a session with **Start Defense** and upload a test thesis PDF that contains selectable text.
2. Click **Extract Thesis Text**. Record a short English presentation that uses terms from the thesis. Save the recording and click **Transcribe Presentation**.
3. Review and save the transcript. Check the matched thesis excerpts, then click **Generate Draft Questions**. Edit the drafts if needed and click **Approve Questions**.
4. Open **Record Answer 1** and **Record Answer 2**. Record and save each answer, click **Transcribe Answer**, and review and save each transcript.
5. Open **View Defense Report**. Request an **AI Draft Review** for each answer, then enter and save teacher scores and feedback.
6. Click **Print / Save PDF**. Confirm that the preview contains both answer transcripts, teacher scores, and saved feedback.

## Troubleshooting

| Symptom | What to check |
| --- | --- |
| Django reports `KeyError: 'DJANGO_SECRET_KEY'` | Run `source .env.local` in the same Terminal tab before starting Django. |
| The microphone is unavailable | Allow microphone access in the browser and macOS settings. |
| PDF extraction produces no text | Try a PDF with selectable text. Image-only scans require OCR. |
| Transcription fails | Check `command -v ffmpeg`, `command -v whisper-cli`, and the Whisper model path. |
| Question generation shows no matching passages | Extract the thesis text and save a presentation transcript that includes terms from the thesis. |
| Question generation or AI review fails | Open Ollama and confirm that `ollama list` includes `qwen2.5:7b`. |

## Current scope

The prototype supports an English-language defense workflow. PDF retrieval uses keyword matching. The AI review scores the content of the transcript against the question. Fact-checking against the thesis, evaluation across several defenses, and support for Russian and Kyrgyz are future work.
