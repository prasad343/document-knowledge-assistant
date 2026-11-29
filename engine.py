import re,os,io,json
from pathlib import Path
import numpy as np
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import httpx
from rag import Retriever, answer as rag_answer
BASE=Path(__file__).parent
def read_pages(name,content):
    if name.lower().endswith('.pdf'):
        reader=PdfReader(io.BytesIO(content));return [(i+1,p.extract_text() or '') for i,p in enumerate(reader.pages)]
    if name.lower().endswith(('.txt','.md')):return [(1,content.decode('utf-8'))]
    raise ValueError('Only PDF, TXT and MD supported')
def chunks(name,pages):
    out=[]
    for page,text in pages:
        for paragraph in re.split(r'\n\s*\n|\n',text):
            words=paragraph.split()
            for i in range(0,len(words),100):
                piece=' '.join(words[max(0,i-20):i+100]);
                if piece:out.append({'document':name,'page':page,'text':piece})
    return out
class Index:
    def __init__(self,semantic=False):
        self.docs={};self.semantic=semantic;self.rebuild()
    def rebuild(self):
        self.items=[c for doc in self.docs.values() for c in doc];self.retriever=Retriever(self.items,self.semantic)
    def add(self,name,content):
        c=chunks(name,read_pages(name,content));
        if not c:raise ValueError('No extractable text; scanned PDFs need OCR first.')
        previous=self.docs.get(name);self.docs[name]=c
        try:self.rebuild()
        except Exception:
            if previous is None:self.docs.pop(name,None)
            else:self.docs[name]=previous
            self.rebuild();raise
        return len(c)
    def search(self,question,k=4):return self.retriever.search(question,k)
    def answer(self,question,use_llm=False):return rag_answer(question,self.retriever,use_llm)
    def summary(self,name):
        if name not in self.docs:raise KeyError(name)
        entries=self.docs[name];text=' '.join(x['text'] for x in entries);sentences=re.split(r'(?<=[.!?])\s+',text);return {'document':name,'chunks':len(entries),'words':len(text.split()),'summary':' '.join(sentences[:5]),'method':'extractive preview (first five sentences)'}
def demo_index(semantic=False):
    index=Index(semantic)
    for p in sorted((BASE/'data').glob('*.txt')):index.add(p.name,p.read_bytes())
    return index
