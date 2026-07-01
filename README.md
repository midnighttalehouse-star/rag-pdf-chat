# RAG PDF Chat

A desktop app to **chat with your PDFs** — ask questions in plain English and get answers grounded in the document's actual content. No coding, no Python install: download, run, paste an API key, upload a PDF, and start asking.

Built with Retrieval-Augmented Generation (RAG): **LangChain** + local **FastEmbed** embeddings + **Chroma** vector database + an LLM served through **OpenRouter**, wrapped in a **NiceGUI** desktop window.

![screenshot](docs/screenshot.png)

## Download

Grab the latest build from the [**Releases**](../../releases) page:

- **Windows** — `RAG-PDF-Chat-Windows.exe` (double-click to run)
- **macOS** — `RAG-PDF-Chat-macOS.zip` (unzip, then open `RAG-PDF-Chat.app`)

These are **unsigned** apps, so the OS will warn you the first time:

- **Windows**: SmartScreen may say "Windows protected your PC" → click **More info** → **Run anyway**.
- **macOS**: Gatekeeper may say the app "cannot be opened" → **right-click** the app → **Open** → **Open**, or allow it under **System Settings → Privacy & Security**.

## Using it

1. Get a free OpenRouter API key at [openrouter.ai/keys](https://openrouter.ai/keys) (you need a small amount of credit for the LLM calls).
2. Launch the app and paste your key into the **OpenRouter API key** field.
3. (Optional) Change the model — defaults to `openai/gpt-4o-mini`.
4. Upload a PDF. It's indexed locally (the first run downloads a small embedding model, ~30s).
5. Ask questions in the chat box.

Your API key stays on your machine; the only outbound calls are to OpenRouter for the answer generation. Embeddings run **locally** and are free.

## How it works

1. The PDF is split into overlapping ~1000-character chunks (`RecursiveCharacterTextSplitter`).
2. Each chunk is embedded locally with `FastEmbedEmbeddings` (no API key, runs on CPU).
3. Vectors are stored in an in-memory `Chroma` database.
4. Your question is embedded too; the 4 closest chunks are retrieved.
5. Those chunks + your question go to the LLM via OpenRouter, which answers using only that context (LangChain LCEL chain).

## Run from source (developers)

```bash
python -m venv venv
source venv/Scripts/activate      # Windows Git Bash
# venv\Scripts\activate           # Windows PowerShell/cmd
# source venv/bin/activate        # macOS/Linux
pip install -r requirements.txt
python main.py
```

`python main.py` opens a browser tab by default (handy for development). Set `RAG_GUI_NATIVE=1` to force the native desktop window without packaging.

## Building the desktop app yourself

```bash
pip install pyinstaller
# Windows — single .exe:
nicegui-pack --name "RAG-PDF-Chat" --onefile --windowed --noconfirm main.py
# macOS — .app bundle:
nicegui-pack --name "RAG-PDF-Chat" --windowed --noconfirm main.py
```

Output lands in `dist/`. Cross-platform builds are produced automatically by the GitHub Actions workflow in [.github/workflows/build.yml](.github/workflows/build.yml) — push a `v*` tag to cut a release with both installers attached.

## Stack

- **LangChain** — orchestration (loading, splitting, retrieval chain)
- **FastEmbed** — local, free embeddings (no API key)
- **Chroma** — vector database for similarity search
- **OpenRouter** — LLM chat completion
- **NiceGUI + pywebview** — desktop UI
- **PyInstaller** — packaging into standalone executables
