#imports
from fastapi import FastAPI
import agent_loop

app = FastAPI()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/request")
async def request(content: str):
    response = await agent_loop.agent_loop(content)
    return response