"""Patch a decoded Namaa APK (apktool dir) to ship one launcher icon per theme.
usage: python3 tools/apk/patch_apk.py <decoded-dir> <icons-dir> <versionCode> <versionName>
"""
import sys,os,re
from PIL import Image
dec,icons,vc,vn=sys.argv[1:5]
KEYS=['namaa','rausch','navy','teal','plum','amber','zumurrud','layli','ramly','sahrawi','talgi','shoroq','naanaa','kakao','laylid','grafit','fahmi','neon','malaki']
mip=os.path.join(dec,'res','mipmap')
size=Image.open(os.path.join(mip,'ic_launcher_namaa.png')).size
print('icon size',size)
for k in KEYS:
    im=Image.open(os.path.join(icons,k+'.png')).convert('RGBA').resize(size,Image.LANCZOS)
    im.save(os.path.join(mip,'ic_launcher_'+k+'.png'))
Image.open(os.path.join(icons,'namaa.png')).convert('RGBA').resize(size,Image.LANCZOS).save(os.path.join(mip,'ic_launcher.png'))
# manifest: add an alias per new key (disabled), cloned from Icon_amber
mf=os.path.join(dec,'AndroidManifest.xml');m=open(mf,encoding='utf-8').read()
tpl=re.search(r'<activity-alias[^>]*Icon_amber".*?</activity-alias>',m,re.S).group(0)
add=''
for k in KEYS:
    if 'Icon_'+k+'"' in m:continue
    add+='\n        '+tpl.replace('ic_launcher_amber','ic_launcher_'+k).replace('Icon_amber','Icon_'+k)
m=m.replace(tpl,tpl+add,1)
open(mf,'w',encoding='utf-8').write(m)
assert all(('Icon_'+k+'"') in m for k in KEYS)
# Bridge.setIcon: replace the hard-coded list of 6 keys with all keys
bp=os.path.join(dec,'smali','com','namaa','app','Bridge.smali');b=open(bp,encoding='utf-8').read()
i=b.index('.method public setIcon(Ljava/lang/String;)V');j=b.index('.end method',i)
meth=b[i:j]
start=meth.index('const/4 v0, 0x6');end=meth.index('const-string v3, "amber"');end=meth.index('aput-object v3, v1, v2',end)+len('aput-object v3, v1, v2')
arr='const/16 v0, 0x%x\n\n    new-array v1, v0, [Ljava/lang/String;\n'%len(KEYS)
for n,k in enumerate(KEYS):arr+='\n    const/16 v2, 0x%x\n\n    const-string v3, "%s"\n\n    aput-object v3, v1, v2\n'%(n,k)
meth=meth[:start]+arr.rstrip('\n')+meth[end:]
b=b[:i]+meth+b[j:]
open(bp,'w',encoding='utf-8').write(b)
# version
y=os.path.join(dec,'apktool.yml');t=open(y).read()
t=re.sub(r"versionCode: .*","versionCode: '%s'"%vc,t);t=re.sub(r"versionName: .*","versionName: '%s'"%vn,t)
open(y,'w').write(t)
print('patched',len(KEYS),'icons; version',vc,vn)
