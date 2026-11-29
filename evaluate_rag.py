import argparse, json, os, re
from pathlib import Path
from rag import domain_retriever, answer, valid_citations
BASE=Path(__file__).parent
DOMAIN='document'
CASES=[('How many annual leave days are provided?', '20 paid annual leave days'), ('When should expense claims be submitted?', '30 calendar days'), ('How often are production database backups performed?', 'backups run daily'), ('What is the hotel spending cap?', 'INR 5,000'), ('What is the annual professional development budget?', 'INR 25,000'), ('How many remote work days each week?', 'two days each week')]
def evaluate(semantic=False,llm=False):
    if semantic:os.environ['SEMANTIC_SEARCH']='1'
    if DOMAIN=='document':
        from engine import demo_index
        retriever=demo_index(semantic).retriever
    else:retriever=domain_retriever(BASE,DOMAIN,semantic=semantic)
    rows=[]
    for question,expected in CASES:
        hits=retriever.search(question);r=answer(question,retriever,llm)
        norm=lambda s:expected.lower() in s.lower()
        cited={int(x) for x in re.findall(r'\[(\d+)\]',r['answer'])}
        rows.append({'question':question,'expected':expected,'hit_at_1':bool(hits and norm(hits[0]['text'])),'hit_at_4':any(norm(h['text']) for h in hits),'answer_match':norm(r['answer']),'citation_ids_valid':valid_citations(r['answer'],hits),'expected_evidence_cited':any(h['id'] in cited and norm(h['text']) for h in hits),'answer_mode':r['mode']})
    n=len(rows)
    return {'backend':retriever.backend,'generation_requested':llm,'generated_answers':sum(r['answer_mode'].startswith('Gemini RAG') for r in rows),'dataset':'Hand-written fictional policy and evaluation questions, not an external benchmark.','cases':rows,**{key:sum(r[key] for r in rows)/n for key in ('hit_at_1','hit_at_4','answer_match','citation_ids_valid','expected_evidence_cited')}}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--semantic',action='store_true');p.add_argument('--llm',action='store_true');args=p.parse_args()
    if args.llm and not os.getenv('GEMINI_API_KEY'):p.error('Set GEMINI_API_KEY first')
    result=evaluate(args.semantic,args.llm);name='rag_evaluation'+('_semantic' if args.semantic else '')+('_live' if args.llm else '')+'.json';(BASE/'artifacts'/name).write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
