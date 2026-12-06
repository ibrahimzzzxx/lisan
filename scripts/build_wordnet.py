import gzip,xml.etree.ElementTree as ET,json,sys,re,hashlib
from pathlib import Path
from collections import defaultdict
out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def norm(s):return re.sub(r'[\u064b-\u065f\u0670\u0640]','',s).strip()
with gzip.open(sys.argv[1]) as f: root=ET.parse(f).getroot()
members=defaultdict(set); senses={}; words=defaultdict(list); synsets={}
for entry in root.iter('LexicalEntry'):
    lemma=entry.find('Lemma')
    if lemma is None:continue
    word=lemma.get('writtenForm','')
    if not word:continue
    for sense in entry.findall('Sense'):
        sid=sense.get('id'); ss=sense.get('synset')
        senses[sid]=(word,ss,sense)
        members[ss].add(word)
        words[norm(word)].append(sid)
for ss in root.iter('Synset'):synsets[ss.get('id')]=ss
buckets=defaultdict(dict)
for key,ids in words.items():
    if not key:continue
    rows=[]
    for sid in ids:
        word,ss,sense=senses[sid]; obj=synsets.get(ss)
        if obj is None:continue
        ants=set()
        for rel in sense.findall('SenseRelation'):
            if rel.get('relType')=='antonym' and rel.get('target') in senses:ants.add(senses[rel.get('target')][0])
        for rel in obj.findall('SynsetRelation'):
            if rel.get('relType')=='antonym':ants.update(members[rel.get('target')])
        rows.append({'word':word,'definition':' '.join(obj.findtext('Definition','').split()),'synonyms':sorted(w for w in members[ss] if norm(w)!=key),'antonyms':sorted(ants)})
    bucket=hashlib.sha256(key.encode()).hexdigest()[:3]
    buckets[bucket][key]=rows
assert len(words)>50000 and 'كتاب' in words
for k,v in buckets.items():(out/(k+'.json')).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('WordNet indexed:',len(words),'normalized words')
