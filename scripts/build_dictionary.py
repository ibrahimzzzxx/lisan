import sqlite3,json,re,sys, pathlib,collections
db=sqlite3.connect(sys.argv[1])
out=pathlib.Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
def norm(s):
    return re.sub(r'[\u064b-\u065f\u0670\u0640\s]','',s or '')
groups=collections.defaultdict(set)
for table,fields in [('nouns',['vocalized','root','wordtype','wazn','definition']),('verbs',['vocalized','root'])]:
    for row in db.execute('SELECT '+','.join(fields)+' FROM '+table):
        word,root,*extra=row
        root=norm(root)
        if not word or not re.fullmatch(r'[\u0621-\u064a]{2,5}',root):continue
        groups[root].add((word,*[str(x or '') for x in (extra if extra else ['فعل','',''])]))
assert 'كتب' in groups and len(groups)>100, 'Dictionary index incomplete'
for root,rows in groups.items():
    (out/(root+'.json')).write_text(json.dumps(sorted(rows),ensure_ascii=False),encoding='utf-8')
(out/'index.json').write_text(json.dumps(sorted(groups),ensure_ascii=False),encoding='utf-8')
print('Roots:',len(groups),'Entries:',sum(map(len,groups.values())))

# Reverse word index, sharded by first letter for mobile clients.
reverse=collections.defaultdict(lambda:collections.defaultdict(set))
for root,rows in groups.items():
    for word,*_ in rows:
        key=norm(word)
        if key and re.fullmatch(r'[\u0621-\u064a]+',key):reverse[key[0]][key].add(root)
for letter,words in reverse.items():
    (out/('words-'+letter+'.json')).write_text(json.dumps({k:sorted(v) for k,v in words.items()},ensure_ascii=False),encoding='utf-8')
