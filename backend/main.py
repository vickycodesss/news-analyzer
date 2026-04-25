"""
News Credibility Analyzer — FastAPI Backend
Multi-Agent AI Pipeline using Anthropic Claude
"""

import asyncio
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="News Credibility Analyzer API", version="1.0.0")

# Allow frontend to talk to backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve frontend files
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# ── Gemini client ─────────────────────────────────────────────
api_key = os.getenv("GEMINI_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
genai.configure(api_key=api_key)

# ── Agent prompts ─────────────────────────────────────────────
AGENT_PROMPTS = {
    "fact_checker": """You are an elite fact-checking agent.
Analyze the article and identify exactly 3 specific factual claims.
For each claim output in this exact format:
CLAIM: [the specific claim]
STATUS: [VERIFIED / UNVERIFIED / FALSE]
REASON: [one concise sentence explaining why]

After the 3 claims, end with:
FACT SCORE: [a number 0-100]""",

    "bias_detector": """You are a media bias analysis expert.
Analyze the article for bias. Output in this exact format:
POLITICAL LEAN: [Far Left / Left / Center-Left / Center / Center-Right / Right / Far Right]
EMOTIONAL LANGUAGE: [list 3 loaded words or phrases found]
ONE-SIDED FRAMING: [Yes or No — then one sentence explaining]
MISSING VOICES: [one sentence on who is not being heard]
BIAS SCORE: [a number 0-10, where 0=no bias, 10=extreme bias]""",

    "context_agent": """You are an investigative journalism expert.
Find what is MISSING from this article. Output in this exact format:
MISSING FACT 1: [important context that was left out]
MISSING FACT 2: [historical background not mentioned]
MISSING FACT 3: [an affected perspective not included]
HIDDEN ANGLE: [one sentence — what story is this article NOT telling]
CONTEXT SCORE: [a number 0-100, where 100=complete context provided]""",

    "judge_agent": """You are a senior editorial intelligence judge.
You have received reports from three specialist agents.
Based on their combined analysis, output:
VERDICT: [exactly one of: CREDIBLE / QUESTIONABLE / UNRELIABLE / MISLEADING]
CREDIBILITY SCORE: [a number 0-100]
SUMMARY: [exactly 2 sentences — what this article gets right and wrong]
READER WARNING: [one sentence — what readers must know before sharing]
RECOMMENDATION: [exactly one of: TRUSTWORTHY / READ WITH CAUTION / VERIFY BEFORE SHARING / DO NOT SHARE]"""
}


# ── Request / Response models ─────────────────────────────────
class AnalyzeRequest(BaseModel):
    article: str


class AgentResult(BaseModel):
    agent: str
    result: str
    score: int | None = None


class AnalyzeResponse(BaseModel):
    fact_checker: AgentResult
    bias_detector: AgentResult
    context_agent: AgentResult
    judge_agent: AgentResult
    verdict: str
    credibility_score: int


# ── Helper: call one agent ────────────────────────────────────
async def call_agent(agent_name: str, system_prompt: str, user_message: str) -> str:
    """Call Gemini with a specific agent's system prompt."""
    loop = asyncio.get_event_loop()
    
    def _call():
        model = genai.GenerativeModel(
            'gemini-2.5-flash',
            system_instruction=system_prompt
        )
        response = model.generate_content(
            user_message,
            generation_config=genai.GenerationConfig(max_output_tokens=800)
        )
        return response.text
        
    return await loop.run_in_executor(None, _call)


def extract_score(text: str, keywords: list[str]) -> int | None:
    """Extract a numeric score from agent output text."""
    import re
    for kw in keywords:
        match = re.search(rf"{kw}\s*SCORE:\s*(\d+)", text, re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def extract_verdict(text: str) -> str:
    """Extract verdict word from judge output."""
    import re
    match = re.search(r"VERDICT:\s*(\w+)", text, re.IGNORECASE)
    return match.group(1).upper() if match else "UNKNOWN"


def extract_credibility(text: str) -> int:
    """Extract credibility score from judge output."""
    import re
    match = re.search(r"CREDIBILITY SCORE:\s*(\d+)", text, re.IGNORECASE)
    return int(match.group(1)) if match else 50


# ── Main endpoint ─────────────────────────────────────────────
@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze_article(request: AnalyzeRequest):
    if not request.article.strip():
        raise HTTPException(status_code=400, detail="Article text is required.")

    if len(request.article) > 15000:
        raise HTTPException(status_code=400, detail="Article too long. Max 15,000 characters.")

    article_msg = f"Analyze this article:\n\n{request.article}"

    # ── Step 1: Run 3 agents in PARALLEL ─────────────────────
    try:
        fact_task    = call_agent("fact_checker",  AGENT_PROMPTS["fact_checker"],  article_msg)
        bias_task    = call_agent("bias_detector", AGENT_PROMPTS["bias_detector"], article_msg)
        context_task = call_agent("context_agent", AGENT_PROMPTS["context_agent"], article_msg)

        fact_res, bias_res, context_res = await asyncio.gather(
            fact_task, bias_task, context_task
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent error: {str(e)}")

    # ── Step 2: Judge reads all 3 reports ────────────────────
    judge_input = f"""Original Article:
{request.article}

--- FACT CHECKER REPORT ---
{fact_res}

--- BIAS DETECTOR REPORT ---
{bias_res}

--- CONTEXT AGENT REPORT ---
{context_res}"""

    try:
        judge_res = await call_agent("judge_agent", AGENT_PROMPTS["judge_agent"], judge_input)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Judge agent error: {str(e)}")

    # ── Step 3: Build response ────────────────────────────────
    return AnalyzeResponse(
        fact_checker=AgentResult(
            agent="Fact Checker",
            result=fact_res,
            score=extract_score(fact_res, ["FACT"])
        ),
        bias_detector=AgentResult(
            agent="Bias Detector",
            result=bias_res,
            score=extract_score(bias_res, ["BIAS"])
        ),
        context_agent=AgentResult(
            agent="Context Agent",
            result=context_res,
            score=extract_score(context_res, ["CONTEXT"])
        ),
        judge_agent=AgentResult(
            agent="Judge Agent",
            result=judge_res,
            score=extract_credibility(judge_res)
        ),
        verdict=extract_verdict(judge_res),
        credibility_score=extract_credibility(judge_res)
    )


# ── Health check ──────────────────────────────────────────────
@app.get("/health")
async def health():
    return {"status": "ok", "model": "gemini-2.5-flash", "agents": 4}


# ── Serve frontend index ──────────────────────────────────────
@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
