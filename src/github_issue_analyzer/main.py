from fastapi import FastAPI, HTTPException

from github_issue_analyzer.llm import analyze_issue
from github_issue_analyzer.schemas import IssueRequest, IssueResponse

app = FastAPI()


@app.post("/analyze", response_model=IssueResponse)
def analyze(request: IssueRequest):
    try:
        result = analyze_issue(request.text)
        return result

    except ValueError as e:
        # Validation or JSON parsing error
        raise HTTPException(status_code=422, detail=str(e))

    except ConnectionError:
        raise HTTPException(status_code=503, detail="LLM service unavailable")

    except Exception:
        # Fallback
        raise HTTPException(status_code=500, detail="Internal server error")