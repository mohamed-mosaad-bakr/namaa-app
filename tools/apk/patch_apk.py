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
Image.open(os.path.join(icons,'laylid.png')).convert('RGBA').resize(size,Image.LANCZOS).save(os.path.join(mip,'ic_launcher.png'))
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

# ---- Biometric unlock (36.9): Bio.smali + Bridge.bio()/bioAvail() + USE_BIOMETRIC ----
BIO=r'''.class public Lcom/namaa/app/Bio;
.super Landroid/hardware/biometrics/BiometricPrompt$AuthenticationCallback;

# interfaces
.implements Ljava/lang/Runnable;
.implements Landroid/content/DialogInterface$OnClickListener;


# instance fields
.field private act:Lcom/namaa/app/MainActivity;

.field private title:Ljava/lang/String;

.field private done:Z


# direct methods
.method public constructor <init>(Lcom/namaa/app/MainActivity;Ljava/lang/String;)V
    .locals 0

    invoke-direct {p0}, Landroid/hardware/biometrics/BiometricPrompt$AuthenticationCallback;-><init>()V

    iput-object p1, p0, Lcom/namaa/app/Bio;->act:Lcom/namaa/app/MainActivity;

    iput-object p2, p0, Lcom/namaa/app/Bio;->title:Ljava/lang/String;

    return-void
.end method

.method private send(II)V
    .locals 4

    iget-boolean v0, p0, Lcom/namaa/app/Bio;->done:Z

    if-nez v0, :cond_end

    const/4 v0, 0x1

    iput-boolean v0, p0, Lcom/namaa/app/Bio;->done:Z

    :try_start_0
    new-instance v0, Ljava/lang/StringBuilder;

    invoke-direct {v0}, Ljava/lang/StringBuilder;-><init>()V

    const-string v1, "window.__nmBio&&window.__nmBio("

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0, p1}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    const-string v1, ","

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0, p2}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;

    const-string v1, ")"

    invoke-virtual {v0, v1}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;

    invoke-virtual {v0}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;

    move-result-object v1

    iget-object v2, p0, Lcom/namaa/app/Bio;->act:Lcom/namaa/app/MainActivity;

    iget-object v2, v2, Lcom/namaa/app/MainActivity;->wv:Landroid/webkit/WebView;

    const/4 v3, 0x0

    invoke-virtual {v2, v1, v3}, Landroid/webkit/WebView;->evaluateJavascript(Ljava/lang/String;Landroid/webkit/ValueCallback;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :catch_0
    :cond_end
    return-void
.end method


# virtual methods
.method public run()V
    .locals 5

    :try_start_0
    iget-object v1, p0, Lcom/namaa/app/Bio;->act:Lcom/namaa/app/MainActivity;

    new-instance v0, Landroid/hardware/biometrics/BiometricPrompt$Builder;

    invoke-direct {v0, v1}, Landroid/hardware/biometrics/BiometricPrompt$Builder;-><init>(Landroid/content/Context;)V

    iget-object v2, p0, Lcom/namaa/app/Bio;->title:Ljava/lang/String;

    invoke-virtual {v0, v2}, Landroid/hardware/biometrics/BiometricPrompt$Builder;->setTitle(Ljava/lang/CharSequence;)Landroid/hardware/biometrics/BiometricPrompt$Builder;

    invoke-virtual {v1}, Landroid/content/Context;->getMainExecutor()Ljava/util/concurrent/Executor;

    move-result-object v3

    const-string v2, "استخدم الرمز"

    invoke-virtual {v0, v2, v3, p0}, Landroid/hardware/biometrics/BiometricPrompt$Builder;->setNegativeButton(Ljava/lang/CharSequence;Ljava/util/concurrent/Executor;Landroid/content/DialogInterface$OnClickListener;)Landroid/hardware/biometrics/BiometricPrompt$Builder;

    invoke-virtual {v0}, Landroid/hardware/biometrics/BiometricPrompt$Builder;->build()Landroid/hardware/biometrics/BiometricPrompt;

    move-result-object v0

    new-instance v4, Landroid/os/CancellationSignal;

    invoke-direct {v4}, Landroid/os/CancellationSignal;-><init>()V

    invoke-virtual {v0, v4, v3, p0}, Landroid/hardware/biometrics/BiometricPrompt;->authenticate(Landroid/os/CancellationSignal;Ljava/util/concurrent/Executor;Landroid/hardware/biometrics/BiometricPrompt$AuthenticationCallback;)V
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    return-void

    :catch_0
    const/4 v0, 0x0

    const/4 v1, -0x2

    invoke-direct {p0, v0, v1}, Lcom/namaa/app/Bio;->send(II)V

    return-void
.end method

.method public onAuthenticationSucceeded(Landroid/hardware/biometrics/BiometricPrompt$AuthenticationResult;)V
    .locals 2

    const/4 v0, 0x1

    const/4 v1, 0x0

    invoke-direct {p0, v0, v1}, Lcom/namaa/app/Bio;->send(II)V

    return-void
.end method

.method public onAuthenticationError(ILjava/lang/CharSequence;)V
    .locals 1

    const/4 v0, 0x0

    invoke-direct {p0, v0, p1}, Lcom/namaa/app/Bio;->send(II)V

    return-void
.end method

.method public onClick(Landroid/content/DialogInterface;I)V
    .locals 2

    const/4 v0, 0x0

    const/4 v1, -0x1

    invoke-direct {p0, v0, v1}, Lcom/namaa/app/Bio;->send(II)V

    return-void
.end method
'''
BRIDGE_BIO=r'''
.method public bio(Ljava/lang/String;)V
    .locals 2
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    const/16 v1, 0x1c

    if-lt v0, v1, :cond_0

    new-instance v0, Lcom/namaa/app/Bio;

    iget-object v1, p0, Lcom/namaa/app/Bridge;->act:Lcom/namaa/app/MainActivity;

    invoke-direct {v0, v1, p1}, Lcom/namaa/app/Bio;-><init>(Lcom/namaa/app/MainActivity;Ljava/lang/String;)V

    invoke-virtual {v1, v0}, Landroid/app/Activity;->runOnUiThread(Ljava/lang/Runnable;)V

    :cond_0
    return-void
.end method

.method public bioAvail()I
    .locals 3
    .annotation runtime Landroid/webkit/JavascriptInterface;
    .end annotation

    :try_start_0
    sget v0, Landroid/os/Build$VERSION;->SDK_INT:I

    const/16 v1, 0x1c

    if-lt v0, v1, :cond_no

    const/16 v1, 0x1d

    if-lt v0, v1, :cond_28

    iget-object v1, p0, Lcom/namaa/app/Bridge;->act:Lcom/namaa/app/MainActivity;

    const-class v2, Landroid/hardware/biometrics/BiometricManager;

    invoke-virtual {v1, v2}, Landroid/content/Context;->getSystemService(Ljava/lang/Class;)Ljava/lang/Object;

    move-result-object v1

    check-cast v1, Landroid/hardware/biometrics/BiometricManager;

    invoke-virtual {v1}, Landroid/hardware/biometrics/BiometricManager;->canAuthenticate()I

    move-result v1

    if-nez v1, :cond_no

    const/4 v0, 0x1

    return v0

    :cond_28
    iget-object v1, p0, Lcom/namaa/app/Bridge;->act:Lcom/namaa/app/MainActivity;

    invoke-virtual {v1}, Landroid/content/Context;->getPackageManager()Landroid/content/pm/PackageManager;

    move-result-object v1

    const-string v2, "android.hardware.fingerprint"

    invoke-virtual {v1, v2}, Landroid/content/pm/PackageManager;->hasSystemFeature(Ljava/lang/String;)Z

    move-result v1

    if-eqz v1, :cond_no

    const/4 v0, 0x1

    return v0
    :try_end_0
    .catch Ljava/lang/Throwable; {:try_start_0 .. :try_end_0} :catch_0

    :cond_no
    const/4 v0, 0x0

    return v0

    :catch_0
    const/4 v0, 0x0

    return v0
.end method
'''
open(os.path.join(dec,'smali','com','namaa','app','Bio.smali'),'w',encoding='utf-8').write(BIO)
b=open(bp,encoding='utf-8').read()
if '.method public bio(' not in b:
    b=b.rstrip('\n')+'\n'+BRIDGE_BIO
    open(bp,'w',encoding='utf-8').write(b)
m=open(mf,encoding='utf-8').read()
for perm in ['android.permission.USE_BIOMETRIC','android.permission.USE_FINGERPRINT']:
    if perm not in m:
        m=m.replace('<uses-permission android:name="android.permission.INTERNET"/>','<uses-permission android:name="android.permission.INTERNET"/>\n    <uses-permission android:name="%s"/>'%perm,1)
open(mf,'w',encoding='utf-8').write(m)
assert 'USE_BIOMETRIC' in m
print('patched biometric bridge')

# ---- Ship the current web app inside the APK (37.8) ----
# The base APK carried build 263, whose first launch saved the old default theme ('namaa').
import shutil
_src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','index.html')
shutil.copyfile(_src,os.path.join(dec,'assets','index.html'))
print('bundled current index.html into assets')
