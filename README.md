# Hot Yoga Studio — Business Analyzer

An interactive business analyzer for a high-end hot yoga studio. Plug in the studio's operational and financial data and get AI-powered insights via Claude.

---

## Project Structure

```
yoga-studio-analyzer/
├── app.py              ← The entire Streamlit application
├── requirements.txt    ← Python dependencies
├── .env.example        ← Template for your API key
├── .env                ← Your actual API key (you create this — see below)
└── README.md           ← This file
```

---

## Setup

### 1. Make sure you have Python installed

This app requires **Python 3.9 or higher**. Check your version:

```bash
python --version
```

### 2. Create a virtual environment (recommended)

This keeps project dependencies isolated from your system Python:

```bash
python -m venv venv
```

Activate it:

- **Mac / Linux:** `source venv/bin/activate`
- **Windows:** `venv\Scripts\activate`

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

This installs three things:
- **streamlit** — runs the web UI
- **anthropic** — official Python SDK for Claude
- **python-dotenv** — loads your `.env` file automatically

### 4. Add your Anthropic API key

Copy the example env file and fill in your key:

```bash
cp .env.example .env
```

Open `.env` in any text editor and replace the placeholder:

```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

You can get a key at [console.anthropic.com](https://console.anthropic.com).

> **Never share your `.env` file or commit it to version control.** It contains your secret key.

### 5. Run the app

```bash
streamlit run app.py
```

Streamlit will automatically open `http://localhost:8501` in your browser. If it doesn't, just navigate there manually.

---

## How It Works

- All inputs on the left update the metric cards instantly (no API call needed for that).
- Hit **Analyze Studio** to send the current numbers to Claude. It returns 3–5 prioritized insights as structured JSON, which the app renders as color-coded cards.
- Change inputs and hit **Re-analyze** to get fresh insights based on the new numbers.

---

## Dependencies

| Package        | Why                                                      |
|----------------|----------------------------------------------------------|
| streamlit      | Turns the Python script into an interactive web app      |
| anthropic      | Official SDK to call Claude's API                        |
| python-dotenv  | Reads the `.env` file so your API key stays out of code  |
