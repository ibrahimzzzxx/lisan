from html.parser import HTMLParser
from pathlib import Path
import json
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set()
        self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:
            assert a['id'] not in self.ids, 'Duplicate ID: '+a['id']
            self.ids.add(a['id'])
        for k in ('href','src'):
            if k in a:self.links.append(a[k])
web=Path('web')
p=Page()
p.feed((web/'index.html').read_text())
for link in p.links:
    if link.startswith('#'):assert link[1:] in p.ids, link
    if link.startswith('./'):assert (web/link.split('?')[0]).exists(),link
for name in ('quiz','quizword','quizchoices','quizstart','verbrows','meaningform','wordform','diacriticsform'):
    assert name in p.ids,name
roots=json.loads((web/'dictionary/index.json').read_text())
assert len(roots)>1000
assert 'كتب' in roots
assert json.loads((web/'dictionary/كتب.json').read_text())
assert 'كتب' in json.loads((web/'dictionary/words-ك.json').read_text())['كتاب']
print('Site structure and dictionary checks passed')
