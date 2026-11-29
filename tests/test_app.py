from fastapi.testclient import TestClient
import uuid
def signed(app):
    c=TestClient(app);assert c.get("/api/auth/me").status_code==401;assert c.post("/api/auth/register",json={"email":uuid.uuid4().hex+"@example.test","password":"demo-password"}).status_code==200;return c
from app import app
from engine import demo_index
from evaluate import evaluate
def test_retrieval():
    i=demo_index();r=i.answer('How many annual leave days?');assert '20 paid annual leave days' in r['answer'];assert r['sources'];assert i.answer('quasar neutrino astrophysics')['mode']=='abstention';assert evaluate()['hit_at_4']>=.8
def test_api_upload_and_reset():
    c=signed(app);assert c.get('/').status_code==200;assert c.get('/api/documents').status_code==200;r=c.post('/api/upload',files={'file':('test.txt',b'Project Zephyr launches on Friday.','text/plain')});assert r.status_code==200;assert 'Friday' in c.post('/api/ask',json={'question':'When does Project Zephyr launch?'}).json()['answer'];assert c.get('/api/summary',params={'name':'test.txt'}).status_code==200;assert c.post('/api/upload',files={'file':('bad.exe',b'bad')}).status_code==422;assert c.delete('/api/documents').status_code==200
