"""GhostCoder FastAPI Backend - AI-powered repo revival service."""
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from typing import Optional

from dotenv import load_dotenv
load_dotenv()

import git
from groq import Groq
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl

# Configure Groq API
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
groq_client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

app = FastAPI(
    title="GhostCoder API",
    description="Spooky AI agent that revives repos by scanning, fixing, and deploying.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class SummonRequest(BaseModel):
    repo_url: HttpUrl = Field(..., description="GitHub repository URL to scan")


class Bug(BaseModel):
    file: str
    line: int
    column: int
    severity: str
    message: str
    symbol: str
    message_id: str


class SummonResponse(BaseModel):
    status: str
    task_id: str
    score: float
    bugs: list[Bug]
    ghost_fix: Optional[str] = None
    files_scanned: int = 0
    repo_url: str


def clone_repo(repo_url: str, temp_dir: str) -> str:
    """Clone repository into temporary directory."""
    repo_path = os.path.join(temp_dir, "repo")
    git.Repo.clone_from(str(repo_url), repo_path, depth=1)
    return repo_path


def run_pylint(repo_path: str, max_files: int = 20) -> list[dict]:
    """Run pylint on repository and return JSON results."""
    import sys
    excluded_dirs = {".git", "venv", ".venv", "node_modules", "__pycache__", "site-packages", "Lib"}
    python_files = []
    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for f in files:
            if f.endswith(".py"):
                python_files.append(os.path.join(root, f))
                if len(python_files) >= max_files:
                    break
        if len(python_files) >= max_files:
            break
    
    if not python_files:
        return []
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pylint", "--output-format=json", "--disable=C,R", "--max-line-length=120"] + python_files,
            capture_output=True,
            text=True,
            timeout=60,
            cwd=repo_path,
        )
        if result.stdout.strip():
            return json.loads(result.stdout)
    except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError) as e:
        print(f"Pylint error: {e}")
    return []


def parse_pylint_results(pylint_output: list[dict], repo_path: str) -> tuple[list[Bug], float]:
    """Parse pylint JSON output and calculate score."""
    bugs = []
    error_count = 0
    warning_count = 0
    
    for item in pylint_output:
        msg_type = item.get("type", "").lower()
        if msg_type not in ("error", "warning", "fatal"):
            continue
        
        file_path = item.get("path", "")
        if repo_path in file_path:
            file_path = file_path.replace(repo_path + "/", "")
        
        bug = Bug(
            file=file_path,
            line=item.get("line", 0),
            column=item.get("column", 0),
            severity=msg_type,
            message=item.get("message", ""),
            symbol=item.get("symbol", ""),
            message_id=item.get("message-id", ""),
        )
        bugs.append(bug)
        
        if msg_type in ("error", "fatal"):
            error_count += 1
        else:
            warning_count += 1
    
    score = max(0.0, 10.0 - (error_count * 1.0) - (warning_count * 0.25))
    return bugs, round(score, 2)


def get_code_context(repo_path: str, file_path: str, line: int, max_lines: int = 30) -> str:
    """Extract limited code context around the error line."""
    full_path = os.path.join(repo_path, file_path)
    if not os.path.exists(full_path):
        return ""
    
    try:
        with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()
        
        start = max(0, line - max_lines - 1)
        end = min(len(lines), line + max_lines)
        
        context = []
        for i, code_line in enumerate(lines[start:end], start=start + 1):
            marker = ">>> " if i == line else "    "
            context.append(f"{marker}{i}: {code_line.rstrip()}")
        
        return "\n".join(context)
    except Exception:
        return ""


async def generate_ai_fix(bug: Bug, code_context: str) -> Optional[str]:
    """Use Groq API (Llama 3) to generate a fix - instant response!"""
    if not code_context or not groq_client:
        return "AI fix unavailable (no GROQ_API_KEY set)"
    
    prompt = f"""Fix this Python error:
File: {bug.file}
Line {bug.line}: {bug.message} ({bug.symbol})

```python
{code_context}
```

Return ONLY a git unified diff patch to fix this error. No explanations."""

    try:
        response = groq_client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a Python debugger. Return ONLY a unified diff patch. No explanations or markdown.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=1000,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI fix error: {str(e)}"


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "alive", "message": "The ghost is awake 👻", "ai": "groq" if groq_client else "none"}


def validate_repo_url(url: str) -> None:
    """Validate that URL looks like a valid repository URL."""
    import re
    pattern = r"^https?://(?:github\.com|gitlab\.com|bitbucket\.org)/[\w.-]+/[\w.-]+(?:\.git)?/?$"
    if not re.match(pattern, url):
        raise HTTPException(
            status_code=400,
            detail="Invalid repository URL. Please use format: https://github.com/username/repository"
        )


@app.post("/summon", response_model=SummonResponse)
async def summon(request: SummonRequest):
    """Summon the ghost to scan and fix a repository."""
    task_id = str(uuid.uuid4())
    repo_url = str(request.repo_url)
    temp_dir = None
    
    validate_repo_url(repo_url)
    
    try:
        temp_dir = tempfile.mkdtemp(prefix="ghostcoder_")
        
        try:
            repo_path = clone_repo(repo_url, temp_dir)
        except git.GitCommandError:
            raise HTTPException(
                status_code=400,
                detail="Repository not found. Check the URL and ensure the repo is public."
            )
        
        python_files = sum(1 for _, _, files in os.walk(repo_path) 
                          for f in files if f.endswith(".py"))
        
        pylint_output = run_pylint(repo_path)
        bugs, score = parse_pylint_results(pylint_output, repo_path)
        
        ghost_fix = None
        critical_bugs = [b for b in bugs if b.severity in ("error", "fatal")]
        if not critical_bugs:
            critical_bugs = [b for b in bugs if b.severity == "warning"][:1]
        if critical_bugs:
            first_bug = critical_bugs[0]
            code_context = get_code_context(repo_path, first_bug.file, first_bug.line)
            ghost_fix = await generate_ai_fix(first_bug, code_context)
        
        return SummonResponse(
            status="completed",
            task_id=task_id,
            score=score,
            bugs=bugs,
            ghost_fix=ghost_fix,
            files_scanned=python_files,
            repo_url=repo_url,
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ghost encountered an error: {str(e)}")
    
    finally:
        if temp_dir and os.path.exists(temp_dir):
            shutil.rmtree(temp_dir, ignore_errors=True)


@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "project": "GhostCoder",
        "version": "1.0",
        "description": "AI-powered repo revival agent (Groq/Llama3)",
        "endpoints": {
            "/summon": "POST - Clone, scan, and fix repos",
            "/health": "GET - Health check",
        },
    }
