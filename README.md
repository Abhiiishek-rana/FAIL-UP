<div align="center">
  <h1>FAIL-UP Note Taker</h1>
  <p><strong>Transform YouTube Videos into Comprehensive, Structured Notes Using AI</strong></p>
</div>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-blue.svg" alt="Python">
  <img src="https://img.shields.io/badge/PySide6-Native_GUI-green.svg" alt="PySide6">
  <img src="https://img.shields.io/badge/LLM-Ollama_|_OpenRouter-orange.svg" alt="LLM">
  <img src="https://img.shields.io/badge/API-OpenRouter-blueviolet.svg" alt="OpenRouter">
  <img src="https://img.shields.io/badge/Playwright-PDF_Export-red.svg" alt="Playwright">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-lightgray.svg" alt="License"></a>
</p>

## 📖 Overview

**FAIL-UP** is an advanced desktop application that acts as your personal AI note-taker. Designed for students, researchers, and continuous learners, it takes any YouTube video link, extracts the transcript, and uses Large Language Models (LLMs) to generate **expert-level, logically structured, and highly readable HTML/PDF notes**.

💰 **100% Free End-to-End Process!** 
You don't have to pay a single cent to use this application. The entire note-taking pipeline is completely free. **You do not need to host a local LLM or have an expensive machine to use it**—you can leverage free cloud generation right out of the box! 

However, if you are a power user who prefers absolute privacy and local processing, you **can also** hook it up to run 100% locally with a local LLM (like Ollama). The choice is yours!

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have **Python 3.9+** and **git** installed on your system.

### 2. Clone the Repository
```bash
git clone https://github.com/Abhiiishek-rana/FAIL-UP.git
cd FAIL-UP
```

### 3. Install Dependencies
Install all required Python packages and PySide6 UI frameworks.
```bash
pip install -r requirements.txt
```

### 4. Install Playwright Browsers 
_Required to enable the PDF export feature._
```bash
playwright install chromium
```

### 5. Get a Free OpenRouter API Key (Cloud Processing)
If you want to use the free cloud processing (no local hardware required), you will need an API key. 
1. Go to [OpenRouter Keys](https://openrouter.ai/settings/keys) and create a free account.
2. Generate an API key. You will need to paste this into the app later.

### 6. Install Local AI (Optional)
If you wish to run generations offline, install [Ollama](https://ollama.com/) and pull your preferred model:
```bash
ollama pull qwen2.5:7b
```

---

## 🎮 How to Use

1. **Launch the Application**:
   ```bash
   python src/main.py
   ```
2. **Input your Source**: Paste the URL of the YouTube video you want to process.
3. **Select your AI Engine**: 
   - Choose `Local` and enter your Ollama model name (e.g., `qwen2.5:7b`).
   - Or choose `Cloud` and enter your OpenRouter API key. *(Don't have one? [Create a free OpenRouter API key here](https://openrouter.ai/settings/keys))*
4. **Generate**: Click the generate button. Watch as the transcript is fetched and elegantly laid out directly into your canvas in real-time.
5. **Export**: Once finished, click **Export to PDF** to save your neatly formatted notes to disk.

---

## 🏗️ Project Architecture

```text
FAIL-UP/
├── src/
│   ├── core/
│   │   ├── llm_engine.py          # AI prompt structure & Ollama/OpenRouter interactions
│   │   ├── pdf_generator.py       # Playwright to HTML-PDF conversion
│   │   └── transcript_fetcher.py  # Regex parsing & youtube-transcript-api logic
│   ├── ui/                        # PySide6 Frontend Components
│   └── main.py                    # Application Entry Point
├── requirements.txt               # App Dependencies
└── README.md
```

---

## 🌟 Support & Feedback

If you enjoy using **FAIL-UP Note Taker**, please consider **starring ⭐️ this repository** to help others discover it! 

Have ideas, found a bug, or want to suggest a new feature? Feel free to open an **[Issue](https://github.com/Abhiiishek-rana/FAIL-UP/issues)**. Your feedback helps make this tool better for everyone.

---

## 🗺️ Roadmap & Future Enhancements

- [ ] Add support for generating flashcards from transcripts
- [ ] Implement integrated dark/light mode toggle
- [ ] Enable batched video processing for entire playlists
- [ ] Add summary length customization parameters

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---
<p align="center">Made with ❤️ by Abhishek Rana</p>
