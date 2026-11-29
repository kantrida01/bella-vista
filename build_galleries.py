from pathlib import Path
import re, html, shutil
from urllib.parse import quote

root = Path("images")
source = Path("index.html").read_text(encoding="utf-8")
out = Path("_site")
groups = {"wohnzimmer":"Wohnzimmer","schlafzimmer":"Schlafzimmer","kinderzimmer":"Kinderzimmer","kueche":"Küche","bad":"Bad","terrasse":"Terrasse","strand":"Strände","rijeka":"Rijeka","opatija":"Opatija"}
legacy = {"strand":(1,3),"rijeka":(4,6),"opatija":(7,9)}
files = {k:[] for k in groups}
for p in root.iterdir():
    if not p.is_file(): continue
    m = re.fullmatch(r"(wohnzimmer|schlafzimmer|kinderzimmer|kueche|bad|terrasse|strand|rijeka|opatija|umgebung)[_-]?(\d+)\.(jpg|jpeg|png|webp|gif|avif)",p.name,re.I)
    if not m: continue
    k,n = m[1].lower(),int(m[2])
    if k == "umgebung":
        k = next((key for key,(a,b) in legacy.items() if a<=n<=b),None)
        if k is None:
            print("Nicht zugeordnet:",p.name,"– bitte strand, rijeka oder opatija als Präfix nutzen")
            continue
    files[k].append((n,p))
for items in files.values():
    items.sort(key=lambda x:(x[0],x[1].name.casefold()))
pattern = re.compile(r'<div class="gallery">\s*(?:<img\b[^>]*>\s*)*</div>')
keys = list(groups)
seen = []
def replace(m):
    if len(seen)>=len(keys): raise ValueError("Unerwartete Galerie")
    k = keys[len(seen)]
    seen.append(k)
    old = dict(re.findall(r'<img src="([^"]*)" alt="([^"]*)">',m[0]))
    rows=[]
    for n,p in files[k]:
        url=quote(p.as_posix(),safe="/")
        alt=old.get(p.as_posix(),html.escape(f"{groups[k]} {n}",quote=True))
        rows.append(f'      <img src="{url}" alt="{alt}">')
    return '<div class="gallery">\n'+'\n'.join(rows)+'\n    </div>'
built = pattern.sub(replace,source)
if seen != keys: raise ValueError("Galeriestruktur unerwartet: "+str(seen))
out.mkdir(exist_ok=True)
(out/"index.html").write_text(built,encoding="utf-8")
shutil.copytree(root,out/root,dirs_exist_ok=True)
for p in Path(".").iterdir():
    if p.is_file() and p.name!="index.html" and p.suffix.lower() in {".css",".js",".png",".jpg",".jpeg",".svg",".ico",".pdf",".woff",".woff2"}: shutil.copy2(p,out/p.name)
for k,items in files.items(): print(k,len(items))
