import json
from pathlib import Path
from fastapi import FastAPI
from pydantic import BaseModel,Field
from fastapi.staticfiles import StaticFiles
from agent import make_agent
R=Path(__file__).resolve().parent
read=lambda n:json.loads((R/n).read_text())
graph=make_agent(read('router_model.json'),read('policy.json'),**read('config.json'))
app=FastAPI(title='Agent Evaluation Toolkit')
class Query(BaseModel):
    query:str=Field(min_length=1,max_length=400)
@app.get('/api/health')
def health():return {'status':'ready','engine':'LangGraph'}
@app.post('/api/chat')
def chat(query:Query):return graph.invoke({'query':query.query})
app.mount('/',StaticFiles(directory=R,html=True),name='ui')
