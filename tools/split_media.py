#!/usr/bin/env python3
"""把離線單檔版實驗室轉成線上版：語音、考題原圖拆成獨立檔案，用到才下載。
用法：python3 tools/split_media.py 離線版.html 線上版.html   （線上版路徑須在 repo 內，在 repo 根目錄執行）"""
import re,sys,json,base64,hashlib,os
src,dst=sys.argv[1:3]
s=open(src,encoding='utf-8',newline='').read()
up='../'*dst.replace('\\','/').count('/')
def save(d,ext,b64):
    b=base64.b64decode(b64); n=hashlib.md5(b).hexdigest()[:12]+ext
    os.makedirs(d,exist_ok=True); p=f'{d}/{n}'
    if not os.path.exists(p): open(p,'wb').write(b)
    return n
# 語音表：值由 base64 改成檔名
nv=0
def voice(m):
    global nv
    nv+=1; return m[1]+'"'+save('voice','.mp3',m[2])[:-4]+'"'
s=re.sub(r'("[\w-]+":\s*)"((?:SUQz|//)[A-Za-z0-9+/=]{300,})"',voice,s)
s,np=re.subn(r"'data:audio/mpeg;base64,'\+VOICE\[(\w+)\]",lambda m:f"'{up}voice/'+VOICE[{m[1]}]+'.mp3'",s)
# 考題原圖（大於約 15KB 的才拆）
ni=0
def img(m):
    global ni
    ni+=1; return up+'img/'+save('img','.png',m[1])
s=re.sub(r'data:image/png;base64,([A-Za-z0-9+/=]{20000,})',img,s)
assert nv and np==1 and not re.search(r'"(?:SUQz|//[A-Za-z0-9])[A-Za-z0-9+/=]{300,}',s),(nv,np)
open(dst,'w',encoding='utf-8',newline='').write(s)
print(f'{dst}: 語音 {nv}、圖 {ni}，{os.path.getsize(src)/1e6 if src!=dst else 0:.1f}MB → {os.path.getsize(dst)/1e3:.0f}KB')
