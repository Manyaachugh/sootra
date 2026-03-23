# SUTRA-AI 🪡

> AI-powered fashion design generator using OpenRouter's Seedream 4.5 diffusion model.

## Project Structure

```
sutra-ai/
├── backend/
│   ├── app.py          # Flask server & /api/generate endpoint
│   ├── requirements.txt
│   └── .env            # API keys (never commit this)
├── frontend/
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── *.{svg,png}     # Logos and mockups
└── .gitignore
```

## Getting Started

### 1. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 2. Configure your API key

Create `backend/.env` (already created):
```
OPENROUTER_API_KEY=your_key_here
```

### 3. Run the server

```bash
python backend/app.py
```

Then open **http://localhost:5000** in your browser.

## Tech Stack

| Layer    | Technology                              |
|----------|-----------------------------------------|
| Frontend | HTML, Vanilla JS, CSS                   |
| Backend  | Python, Flask, Waitress                 |
| AI Model | ByteDance Seedream 4.5 via OpenRouter   |
