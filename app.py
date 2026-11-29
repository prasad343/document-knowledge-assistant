from workspace import install, log, current, upload_rows, save_upload, reset_uploads
from fastapi import Request as HTTPRequest
from pathlib import Path
import os,threading
from fastapi import FastAPI,HTTPException,UploadFile,File
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel,Field
from engine import demo_index
BASE=Path(__file__).parent;app=FastAPI(title='Document Knowledge Assistant',version='1.0.0');app.mount('/static',StaticFiles(directory=BASE/'static'),name='static');lock=threading.RLock()
def get_index(request):
    idx=demo_index(os.getenv('SEMANTIC_SEARCH')=='1')
    for name,content in upload_rows(current(request)):idx.add(name,content)
    return idx
class Question(BaseModel):
    question:str=Field(min_length=3,max_length=2000);use_llm:bool=False
@app.get('/')
def home():return FileResponse(BASE/'static/index.html')
@app.get('/health')
def health():return {'status':'ok'}
@app.get('/api/documents')
def docs(request:HTTPRequest):
    index=get_index(request)
    with lock:return {'documents':[{'name':k,'chunks':len(v)} for k,v in index.docs.items()],'retrieval':index.retriever.backend,'llm_configured':bool(os.getenv('GEMINI_API_KEY'))}
@app.post('/api/upload')
def upload(request:HTTPRequest,file:UploadFile=File(...)):
    index=get_index(request)
    content=file.file.read(5*1024*1024+1);name=Path(file.filename or 'unknown').name
    if len(content)>5*1024*1024:raise HTTPException(413,'Maximum upload size is 5 MB')
    try:
        with lock:
            if len(index.docs)>=30 and name not in index.docs:raise ValueError('Maximum 30 indexed documents')
            count=index.add(name,content);save_upload(current(request),name,content);log(request,"Document indexed",{"name":name,"chunks":count})
        return {'name':name,'chunks':count}
    except Exception as e:raise HTTPException(422,'Could not index document: '+str(e))
@app.post('/api/ask')
def ask(q:Question,request:HTTPRequest):
    index=get_index(request)
    try:
        with lock:
            r=index.answer(q.question,q.use_llm);log(request,"Question answered",{"mode":r["mode"],"sources":[x["document"] for x in r["sources"]]});return r
    except ValueError as e:raise HTTPException(400,str(e))
    except Exception:raise HTTPException(502,'Generation failed; retry in local mode or check provider configuration.')
@app.get('/api/summary')
def summary(name:str,request:HTTPRequest):
    index=get_index(request)
    try:
        with lock:return index.summary(name)
    except KeyError:raise HTTPException(404,'Unknown document')
@app.delete('/api/documents')
def reset(request:HTTPRequest):
    with lock:reset_uploads(current(request));log(request,"Library reset",{})
    return {'status':'reset'}

install(app,'document')
