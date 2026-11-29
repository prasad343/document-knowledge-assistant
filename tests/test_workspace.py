from fastapi.testclient import TestClient
from app import app
import uuid

def register(c):
    email=uuid.uuid4().hex+'@example.test';password='test-password-123';assert c.post('/api/auth/register',json={'email':email,'password':password}).status_code==200;return email,password

def test_sessions_and_reports():
    a=TestClient(app);b=TestClient(app);assert a.get('/api/workspace/history').status_code==401
    email,password=register(a);register(b);assert a.get('/api/auth/me').json()['email']==email
    assert a.get('/api/workspace/report.csv').status_code==200
    assert a.post('/api/auth/logout').status_code==200;assert a.get('/api/auth/me').status_code==401
    assert a.post('/api/auth/login',json={'email':email,'password':'wrong-pass'}).status_code==401
    assert a.post('/api/auth/login',json={'email':email,'password':password}).status_code==200
    assert a.get('/api/workspace/history').json()['rows']==[]
    assert b.get('/api/workspace/history').json()['rows']==[]

def test_private_upload():
    a=TestClient(app);b=TestClient(app);register(a);register(b)
    assert a.post('/api/upload',files={'file':('private.txt',b'Unique project alpha begins Tuesday.','text/plain')}).status_code==200
    assert any(x['name']=='private.txt' for x in a.get('/api/documents').json()['documents'])
    assert not any(x['name']=='private.txt' for x in b.get('/api/documents').json()['documents'])
    assert a.get('/api/workspace/history').json()['rows'];assert not b.get('/api/workspace/history').json()['rows']
