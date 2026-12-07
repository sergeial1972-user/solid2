#imports
from fastapi import FastAPI
import agent_loop

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/login")
