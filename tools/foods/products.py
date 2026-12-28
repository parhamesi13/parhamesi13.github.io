"""Makes foods/p/, the packaged products that search finds while you type, from the Open Food Facts export.

  zcat en.openfoodfacts.org.products.csv.gz | python3 tools/foods/products.py

The export: https://openfoodfacts-ds.s3.eu-west-3.amazonaws.com/en.openfoodfacts.org.products.csv.gz (ODbL).
Every file holds the products that have a word starting with the letters in its name, best known first.
When there are more than CAP, the file keeps the first CAP and longer names split the rest.
"""
import hashlib,json,os,re,shutil,sys,unicodedata
from collections import defaultdict
CAP=1000
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../foods')
HOME=('en:canada','en:united-states')
NEAR=('en:united-kingdom','en:ireland','en:australia','en:new-zealand')
def plain(s):return ''.join(c for c in unicodedata.normalize('NFKD',s) if not unicodedata.combining(c)).lower().replace('’',"'")
SKIP=set('and the of with in de la le les et du des au aux a con di en el flavored flavoured'.split())
# the app cuts words in the same way, see wordsOf in app.js
def words(s):return re.findall(r'[a-z0-9]+',plain(s).replace("'",'').replace('&',' '))
def num(s):
    try:v=float(s)
    except ValueError:return None
    return v if 0<=v<1e5 else None
def fmt(v):return '' if v is None else ('%.1f'%v).rstrip('0').rstrip('.') or '0'
def tidy(s):
    s=re.sub(r'\s+',' ',s.replace('&quot;','"').replace('&amp;','&').replace('&#39;',"'")).strip(' ,.-')
    if s.isupper() or s.islower():s=re.sub(r"(^|[\s(/&-])([a-z])",lambda m:m[1]+m[2].upper(),s.lower())
    return s
UNIT={'tablespoon':'tbsp','tablespoons':'tbsp','tbs':'tbsp','tbsps':'tbsp','teaspoon':'tsp','teaspoons':'tsp','cups':'cup','tasse':'cup','tasses':'cup'}
def piece(t):
    """what one of the serving weighs: '2 cookies (30 g)' is cookie:15, '0.25 cup (30 g)' is cup:120"""
    m=re.match(r'(?i)^(about )?(\d+\.\d+|\d+/\d+|\d+)\s*([a-z][a-z .-]*?)\s*\(\s*(\d+(?:[.,]\d+)?)\s*(g|ml)\s*\)$',t.strip())
    if not m:return''
    a,b=(m[2].split('/')+['1'])[:2]
    if not float(a) or not float(b):return''
    u=m[3].lower().strip(' .');g=float(m[4].replace(',','.'))/(float(a)/float(b))
    u='scoop' if 'scoop' in u else UNIT.get(u,u)
    if re.fullmatch(r'(fl\.? ?)?(oz|onz|ounces?|onza?|oza)|g|gr|grm|grams?|ml|mlt|l|lb|serving|servings|portion|portions|porci.*|about.*',u) or len(u)>16 or not .2<=g<=1500:return''
    if u[-1]=='s' and u[-2:]!='ss' and float(a)/float(b)>1:u=re.sub(r'(?<=[^aeiou])ies$','y',u) if u.endswith('ies') and u!='cookies' else u[:-1]
    return u+':'+fmt(g)
def row(r,ix):
    g=lambda k:r[ix[k]].strip()
    k=num(g('energy-kcal_100g'));name=tidy(g('product_name'))
    if k is None or k>900 or len(name)<2 or not re.search('[a-zA-Z]{2}',plain(name)) or re.search('[\u0370-\u1cff\u2e80-\uffef]',name+g('brands')):return
    if g('data_quality_errors_tags'):return
    p,c,f=(num(g(x+'_100g')) for x in('proteins','carbohydrates','fat'))
    if None in(p,c,f) or p+c+f>105:return
    if k==0 and p+c+f>3:return
    fib,alc=num(g('fiber_100g'))or 0,num(g('alcohol_100g'))or 0
    e=4*p+4*c+9*f
    # calories have to agree with protein, carbs and fat. Fiber, sweeteners and alcohol explain some gaps
    if not alc and not(e-4*fib-.2*e-15-(2.4*c if re.search(r'e9(5[3-9]|6[0-9])',g('additives_tags')) else 0)<=k<=e*1.2+15):return
    lands=set(g('countries_tags').split(','));scans=int(num(g('unique_scans_n'))or 0)
    home=any(x in lands for x in HOME);near=any(x in lands for x in NEAR);ca='en:canada' in lands
    if not(ca or home and scans>=1 or near and scans>=2 or scans>=40):return
    brand=tidy(g('brands').split(',')[0]);brand='' if re.fullmatch(r'(?i)(unknown|no brand|n/?a|none|sans marque)',brand) else brand
    if re.search(r'(?i)\b(services|s\.?r\.?l|s\.?a\.?s?|n\.?v|gmbh|ltd|limited|inc|llc|corp|corporation|company|co|usa)\b\.?(/|$)',brand):brand=re.sub(r'(?i)[ ,]*\b(technical|services|international|foods?|s\.?r\.?l|s\.?a\.?s?(/n\.?v)?|n\.?v|gmbh|ltd|limited|inc|llc|corp|corporation|company|co|usa)\b\.?','',brand).strip(' ,.&/-')
    if len(name)>70:name=name[:70].rsplit(' ',1)[0]
    if brand and plain(brand) in plain(name):full=name
    else:full=(brand+' '+name).strip()
    sug,sat,na=(num(g(x+'_100g')) for x in('sugars','saturated-fat','sodium'))
    ad=[];[ad.append(m[1]) for t in g('additives_tags').split(',') if(m:=re.match(r'en:e(\d{3,4}[a-f]?)(?![a-z0-9])',t)) and m[1] not in ad]
    nova=g('nova_group')[:1];sv=num(g('serving_quantity'));txt=g('serving_size')+' '+g('quantity')
    ml=bool(re.search(r'(?i)\d\s*(ml|cl|l|fl)\b',txt)) and not re.search(r'(?i)\d\s*k?g\b',txt)
    known=g('additives_n')!='' or nova
    rank=scans*(8 if ca else 4 if home else 1 if near else .3)+(2 if ca else 0)+(num(g('completeness'))or 0)
    return rank,full[:90],[full[:90],fmt(round(k)),fmt(p),fmt(c),fmt(f),fmt(sug),fmt(num(g('fiber_100g'))),fmt(sat),'' if na is None else str(round(na*1000)),nova if known else '-',' '.join(ad),str(round(sv)) if sv and 1<=sv<=1500 else '','1' if ml else '',g('code'),piece(g('serving_size'))]
def main():
    ix={k:i for i,k in enumerate(sys.stdin.readline().rstrip('\n').split('\t'))};all_=[]
    for l in sys.stdin:
        r=l.rstrip('\n').split('\t')
        if len(r)<len(ix)or not r[ix['energy-kcal_100g']]:continue
        x=row(r,ix)
        if x:all_.append(x)
    all_.sort(key=lambda x:(-x[0],x[1]));seen=set();keep=[]
    for x in all_:
        k=' '.join(sorted(set(words(x[1]))))
        if not k or k in seen:continue
        seen.add(k);keep.append(x)
    rows=['\t'.join(x[2]).rstrip('\t') for x in keep];ws=[sorted(set(words(x[1]))) for x in keep]
    d=os.path.join(OUT,'p');shutil.rmtree(d,ignore_errors=True);os.makedirs(d);node={};size=0;h=hashlib.sha1()
    def cut(pre,ids):
        nonlocal size
        t='\n'.join(rows[i] for i in ids[:CAP]);node[pre]=len(ids)
        open(os.path.join(d,pre+'.txt'),'w').write(t);size+=len(t.encode());h.update(t.encode())
        if len(ids)<=CAP:return
        sub=defaultdict(list)
        for i in ids:
            for c in {w[len(pre)] for w in ws[i] if w not in SKIP and w.startswith(pre) and len(w)>len(pre)}:sub[c].append(i)
        for c in sorted(sub):cut(pre+c,sub[c])
    first=defaultdict(list)
    for i,l in enumerate(ws):
        for p in {w[:2] for w in l if len(w)>1 and w not in SKIP}:first[p].append(i)
    for p in sorted(first):cut(p,first[p])
    # the list of files, so the app never asks for one that is not there. 1 means it holds everything
    json.dump({'n':len(rows),'v':h.hexdigest()[:8],'f':' '.join(k+('' if node[k]>CAP else '.') for k in sorted(node))},open(os.path.join(OUT,'p.json'),'w'),separators=(',',':'))
    print(len(all_),'good,',len(rows),'kept,',len(node),'files,',round(size/1e6,1),'MB, list',os.path.getsize(os.path.join(OUT,'p.json')))
main()
