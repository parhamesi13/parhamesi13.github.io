"""Makes foods/basics.txt, the foods that are always on the phone, from USDA FoodData Central (public domain, CC0).

  python3 tools/foods/basics.py surveyDownload.json FoodData_Central_sr_legacy_food_json_2018-04.json

Both files: https://fdc.nal.usda.gov/download-datasets (FNDDS 2021-2023 and SR Legacy, JSON).
Persian dishes are not in there, so they are worked out from their ingredients in dishes.json.
Processing (1 to 4) and additives are not known by USDA. They are set for each kind of food and the app calls them estimated.
A line: name, calories, protein, carbs, fat, sugar, fiber, saturated fat, sodium mg, processing, additives, usual grams, p for a worked out dish,
and what one cup, slice or piece weighs. Lines that start with = only give those weights to a food in app.js.
"""
import json,os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,'../../foods/basics.txt')
NUT=['208','203','205','204','269','291','606','307']
def fmt(v):return '' if v is None else ('%.1f'%v).rstrip('0').rstrip('.') or '0'
def nutrients(f):
    n={i['nutrient']['number']:i.get('amount') for i in f['foodNutrients']};return[n.get(k) for k in NUT]
def level(cat,name):
    """processing 1 to 4 and a usual number of additives, by the kind of food"""
    c,n=cat.lower(),name.lower();has=lambda w,s=c:re.search(w,s)
    if has(r'\b(raw|fresh)\b',n) and not has('fast|restaurant|sausage'):return 1,0
    if has('soft drinks|sport and energy|candy|sweets|cookies|cakes|doughnuts|ice cream|frankfurter|sausage|cold cuts|cured|nutrition bars|cereal bars|gelatins|pudding|nuggets|meat-alternative|margarine|protein and nutritional|nutritional bev|fruit drinks|shakes|sugar substitutes|diet '):return 4,3
    if has('fast food|restaurant|pizza|burgers|breakfast cereals|ready-to-eat|crackers|snack|chips|pretzel|baked products|yeast breads|rolls and buns|bagels|biscuits|pancakes|turnovers|tortillas|ramen|fillet sandwich|dressings|mayonnaise|macaroni and cheese|bacon|cream substitutes|flavored milk|condiments'):return 4,2
    if has('sandwich|mixed dish|cheese|french fr|soups|dips|sauces|jams|nachos|burritos|egg rolls|fried|gravies|meals|pickles|popcorn|liquor|wine|beer|plant-based milk|legume dishes|vegetable dishes|stir-fry|mashed') or has(r'canned|breaded|smoked|sweetened|syrup',n):return 3,0
    if has('oil|butter|sugars|spices|juice') or has('oil|butter|flour|dried|salted',n):return 2,0
    return 1,0
def name(s):
    s=re.sub(r'\s*\((Includes|includes)[^)]*\)','',s)
    s=s.replace(', includes skin','')
    s=re.sub(r',?\s*\b(NFS|NS as to [^,;]*)','',s);s=re.sub(r'\s+',' ',s).strip(' ,')
    # brand names are in capitals there
    s=re.sub(r'^(Beverages|Fast foods?|Cereals ready-to-eat|Restaurant, [^,]*|Snacks|Candies),? (?=\S)','',re.sub("McDONALD'S","McDonald's",s))
    s=re.sub(r"\b[A-Z][A-Z'&.-]{2,}[A-Z]\b",lambda m:m[0] if m[0] in('BBQ','USDA') else m[0].capitalize(),s)
    return s[:1].upper()+s[1:]
def grams(f):
    p=sorted(f.get('foodPortions')or[],key=lambda x:x.get('sequenceNumber')or 99)
    q=[x for x in p if 'not specified' in(x.get('portionDescription')or'')]
    g=(q or p or[{}])[0].get('gramWeight')or 100
    return round(g) if 1<=g<=900 else 100
NOT=r'(?i)not specified|guideline|inch|yield|fl oz|\boz\b|\blb\b|refuse|calorie|gerber|303 x|nlea|serving|sauce|\bNS\b|any size|single|unit|excluding|with ice|recipe|quart|roast$'
def portions(f):
    """real weights of a cup, a spoon, a slice or a piece, at most 7. A line keeps them as cup:240|slice:28"""
    out={}
    for p in sorted(f.get('foodPortions')or[],key=lambda x:x.get('sequenceNumber')or 99):
        a=p.get('amount')or 1;t=p.get('portionDescription')or p.get('modifier')or'';g=p.get('gramWeight')or 0
        if re.search(NOT,t) and not re.match(r'(1 )?cup \(8 fl oz\)',t):continue
        t=re.sub(r'^1 ','',t);t=re.sub(r'\s*\(.*?\)','',t);t=re.sub(r', NFS$','',t).strip().lower()
        c=re.match(r'(cup|tablespoon|tbsp|teaspoon|tsp)\b',t)
        if 'scoop' in t:t='scoop'
        if c:t={'tablespoon':'tbsp','teaspoon':'tsp'}.get(c[1],c[1])
        if t and len(t)<=24 and not re.search('[:|]',t) and t not in out and .1<=g/a<=2000:out[t]=g/a
        if len(out)>6:break
    return'|'.join(k+':'+fmt(v) for k,v in out.items())
def main(survey,legacy):
    rows,seen={},set()
    def add(n,v,pc,ad,g,mark='',po=''):
        k=' '.join(sorted(set(re.findall(r'[a-z0-9%]+',n.lower()))))
        if k in seen or None in v[:4] or v[0]>902 or len(n)>95:return
        seen.add(k);rows[n]='\t'.join([n,str(round(v[0])),*map(fmt,v[1:7]),'' if v[7] is None else str(round(v[7])),str(pc),str(ad),str(g),mark,po]).rstrip('\t')
    L=json.load(open(legacy))['SRLegacyFoods'];by={f['description']:nutrients(f) for f in L}
    for d in json.load(open(os.path.join(HERE,'dishes.json'))):
        t=[0]*8
        for ing,g in d['of'].items():
            v=by[ing]
            for j in range(8):t[j]+=(v[j]or 0)*g/100
        t[7]+=d.get('salt',0)*393
        assert d['makes']>=sum(t[1:4]),d['n']
        add(d['n'],[x*100/d['makes'] for x in t],d.get('pc',1),0,d['g'],'p')
    for f in json.load(open(survey))['SurveyFoods']:
        c=(f.get('wweiaFoodCategory')or{}).get('wweiaFoodCategoryDescription','')
        if re.search(r'(?i)baby|formula|human milk|not included',c):continue
        n=name(f['description']);add(n,nutrients(f),*level(c,n),grams(f),'',portions(f))
    for f in L:
        c=f['foodCategory']['description'];s=f['description']
        if re.search('Baby|Alaska',c) or 'Alaska Native' in s or c in('Beef Products','Lamb, Veal, and Game Products','Pork Products') and re.search('separable|imported|New Zealand|Australian',s):continue
        n=name(s);add(n,nutrients(f),*level(c,n),grams(f),'',portions(f))
    # weights of a cup or a piece for the foods that are written in app.js. Their nutrition stays there
    S={f['description']:f for f in json.load(open(survey))['SurveyFoods']};S.update({f['description']:f for f in L})
    for n,d in json.load(open(os.path.join(HERE,'pieces.json'))).items():
        assert portions(S[d]),d
        rows['='+n]='\t'.join(['='+n]+['']*12+[portions(S[d])])
    t='\n'.join(rows.values());open(OUT,'w').write(t);print(len(rows),'foods,',round(len(t.encode())/1e3),'KB')
main(*sys.argv[1:])
