"""Gives sw.js a new version from the contents of the files it keeps, so installed copies update."""
import hashlib,json,os,re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
s=open('sw.js').read();files=json.loads(re.search(r'F=(\[.*?\])',s)[1])
h=hashlib.sha1()
for f in files[1:]+['sw.js']:h.update(re.sub(rb'bitewise-[0-9a-f]{10}',b'',open(f,'rb').read()))
open('sw.js','w').write(re.sub(r'bitewise-[0-9a-f]{10}','bitewise-'+h.hexdigest()[:10],s))
