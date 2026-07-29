# FAST API BASED SERVER for RAG Pipeline
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from query import setup_qa_chain, ask_question
import uvicorn

app = FastAPI(title="MINI RAG API")

# CORS middle to restrict communication with frontend React
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

print("Loading QA Chain")

qa_chain = setup_qa_chain()

print("Ready")

# Request Model

class QuestionRequest(BaseModel):
    question: str

# Response Model

class AnswerResponse(BaseModel):
    question: str
    answer: str

@app.get("/")
def health():
    return {
        "status": "Mini RAG running",
        "model": "llama-3.1-8b-instant",
        "llm": "Groq Llama3"
    }

@app.post("/ask", response_model=AnswerResponse)
async def ask(request: QuestionRequest):
    ans = ask_question(qa_chain, request.question)
    return {
        "question": request.question,
        "answer": ans
    }

if __name__ == "__main__":
    uvicorn.run(
       "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )