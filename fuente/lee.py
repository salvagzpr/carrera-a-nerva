import json,sys,re
r=json.load(open(sys.argv[1]));t=''.join(m.group(1) for x in r for m in [re.search(r'@@@(.*)@@@',x['text'],re.S)] if m)
print(len(t));d=json.loads(t);json.dump(d,open(sys.argv[2],'w'),ensure_ascii=False)
print({k:len(v) for k,v in d.items()});print(d['st'],d['plaza'])
from collections import Counter
print(Counter(p[1] for p in d['poi']).most_common(20))
print([p[0] for p in d['poi'] if p[1] in('place_of_worship','townhall','bullring','park','stadium','sports_centre','museum','attraction','fuel','bar','school','monument','memorial')][:60])
print([ (p[0],p[1]) for p in d['place'] if p[1] in('town','village','city')])
print(Counter(b[2] for b in d['build']), [b[1] for b in d['build'] if b[1]])
