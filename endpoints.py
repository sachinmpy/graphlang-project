import asyncio
import sys
sys.path.append("app/graphengine")
sys.path.append("app/exampleagent")
from fastapi import FastAPI
from pydantic import BaseModel
import uuid

from exampleagent.agent import create_agent
from graphengine.engine import StateGraph, WorkFlowEngine
from main import main


app = FastAPI()

class GraphRequest(BaseModel):
    nodes: list[str]
    edges: list[dict[str, str]]

internal_data = {
    "graphs": [
    ]
}

class GraphModel(BaseModel):
    id: str
    state: dict[str, str]
    filepath: str | None



@app.get("/")
async def root():
    return {"Hello": "World"}

@app.get("/ping")
async def ping():
    return {"ping": "pong"}


@app.post("/graph/create")
async def create(model: GraphRequest):
    uid = uuid.uuid4()


    internal_data["graphs"].append(uid)
    return {"model_id": uid}


@app.post("/graph/runid")
async def run(model: GraphModel):
    res = main(filepath=model.filepath)

    with open("logs.log", "r") as f:
        source = list(f.readlines())
    return {"result": res, "log": source}

# @app.post("/graph/runexample")
# async def 