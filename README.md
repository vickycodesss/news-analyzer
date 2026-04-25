# 🔍 News Credibility Analyzer
### Multi-Agent AI System — Python FastAPI + Anthropic Claude

A production-grade AI project where **4 specialized Claude agents** independently analyze any news article for facts, bias, missing context, and overall credibility — powered by a Python FastAPI backend.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                   FRONTEND (HTML/JS)                 │
│              User pastes article → clicks Run        │
└────────────────────┬────────────────────────────────┘
                     │  POST /analyze
                     ▼
┌─────────────────────────────────────────────────────┐
│              PYTHON FASTAPI BACKEND                  │
│                                                      │
│   ┌─────────────────────────────────────────────┐   │
│   │         PARALLEL AGENT PIPELINE              │   │
│   │                                              │   │
│   │  Agent 01          Agent 02       Agent 03   │   │
│   │  Fact Checker  ──  Bias Detector  ─  Context │   │
│   │     ↓                  ↓              ↓      │   │
│   │  ┌─────────────────────────────────────┐     │   │
│   │  │         Agent 04 — Judge Agent       │     │   │
│   │  │   Reads all 3 reports → Final Verdict│     │   │
│   │  └─────────────────────────────────────┘     │   │
│   └─────────────────────────────────────────────┘   │
└─────────────────────┬───────────────────────────────┘
                      │  API calls
                      ▼
┌─────────────────────────────────────────────────────┐
│              ANTHROPIC CLAUDE API                    │
│         claude-sonnet-4-20250514                     │
└─────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
news-analyzer/
├── backend/
│   ├── main.py            ← FastAPI app, agent pipeline
│   ├── requirements.txt   ← Python dependencies
│   └── .env               ← API key (never commit this!)
├── frontend/
│   └── index.html         ← UI — calls backend API
└── README.md
```

---

## 🚀 How to Run

### Step 1 — Clone & navigate
```bash
git clone https://github.com/yourusername/news-analyzer.git
cd news-analyzer
```

### Step 2 — Set up Python backend
```bash
cd backend
pip install -r requirements.txt
```

### Step 3 — Add your API key
Open `backend/.env` and paste your key:
```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```
Get a free key at: https://console.anthropic.com

### Step 4 — Run the backend
```bash
python main.py
```
You'll see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 5 — Open the frontend
Open `frontend/index.html` in your browser, or visit `http://localhost:8000`

---

## 🤖 The 4 AI Agents

| Agent | Job | Output |
|-------|-----|--------|
| **Fact Checker** | Verifies 3 specific claims | VERIFIED / UNVERIFIED / FALSE + score |
| **Bias Detector** | Spots political slant & emotional language | Bias score 0-10 |
| **Context Agent** | Finds what the article is hiding | Missing facts + hidden angle |
| **Judge Agent** | Reads all 3 reports, final verdict | Credibility score 0-100 |

---

## 🔌 API Endpoints

```
POST /analyze     → Main analysis endpoint
GET  /health      → Check server status
GET  /            → Serve frontend
```

**Request:**
```json
{ "article": "Paste your news article text here..." }
```

**Response:**
```json
{
  "fact_checker":   { "agent": "Fact Checker",   "result": "...", "score": 72 },
  "bias_detector":  { "agent": "Bias Detector",  "result": "...", "score": 7  },
  "context_agent":  { "agent": "Context Agent",  "result": "...", "score": 40 },
  "judge_agent":    { "agent": "Judge Agent",    "result": "...", "score": 55 },
  "verdict": "QUESTIONABLE",
  "credibility_score": 55
}
```

---

## 🛠️ Tech Stack

- **Backend:** Python 3.11, FastAPI, Uvicorn, asyncio
- **AI:** Anthropic Claude Sonnet (claude-sonnet-4-20250514)
- **Frontend:** Vanilla HTML/CSS/JavaScript
- **Agent pattern:** Parallel execution → sequential judge

---

## 💡 What This Demonstrates (For Recruiters)

- ✅ Multi-agent AI pipeline design
- ✅ Async parallel API calls with `asyncio.gather()`
- ✅ RESTful API design with FastAPI + Pydantic models
- ✅ Prompt engineering for specialized agents
- ✅ Clean separation of frontend / backend
- ✅ Real-world problem solving (misinformation detection)
- ✅ Production-ready code structure

---

## 📄 License
MIT — free to use and modify.
