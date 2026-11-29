import json
from pathlib import Path
from engine import demo_index
CASES=[('How many annual leave days are provided?','20 paid annual leave days'),('When should expense claims be submitted?','30 calendar days'),('How often are production database backups performed?','backups run daily'),('What is the hotel spending cap?','INR 5,000'),('What is the annual professional development budget?','INR 25,000'),('How many remote work days each week?','two days each week')]
def evaluate():
    idx=demo_index();rows=[]
    for q,expected in CASES:
        hits=idx.search(q);r=idx.answer(q);rows.append({'question':q,'expected':expected,'hit_at_1':bool(hits and expected.lower() in hits[0]['text'].lower()),'hit_at_4':any(expected.lower() in h['text'].lower() for h in hits),'answer_contains_expected':expected.lower() in r['answer'].lower()})
    return {'dataset':'six hand-written questions on fictional policies; not a benchmark','cases':rows,'hit_at_1':sum(r['hit_at_1'] for r in rows)/len(rows),'hit_at_4':sum(r['hit_at_4'] for r in rows)/len(rows),'answer_match':sum(r['answer_contains_expected'] for r in rows)/len(rows)}
if __name__=='__main__':
    r=evaluate();Path('artifacts/metrics.json').write_text(json.dumps(r,indent=2));print(json.dumps(r,indent=2))
