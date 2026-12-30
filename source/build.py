"""Reconstruit ../index.html. Avant : npm install katex@0.16.11 dans ce dossier."""
import re,html,json,subprocess,pathlib
D=pathlib.Path(__file__).parent; REPO="https://github.com/yann99-pnj/formation-commande"
maths=[]
def stash(tex,disp): maths.append([tex,disp]); return f"\x01{len(maths)-1}\x02"
def inl(t):
    codes=[]
    t=re.sub(r'`([^`]+)`',lambda m:(codes.append(m[1]),f"\x03{len(codes)-1}\x04")[1],t)
    t=re.sub(r'\$([^$]+)\$',lambda m:stash(m[1],False),t)
    t=html.escape(t,quote=False); t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r' ([:;?!%])',' \\1',t)
    return re.sub('\x03(\\d+)\x04',lambda m:'<code>'+html.escape(codes[int(m[1])])+'</code>',t)
KW=r'\b(import|from|as|def|return|for|in|if|else|elif|and|or|not|while|const|static|void|volatile|float|int|long|unsigned|byte|True|False|lambda)\b'
def hl(s):
    out='';pos=0
    for m in re.finditer(r'"""[\s\S]*?"""|//[^\n]*|#[^\n]*|f?"[^"\n]*"|'+KW,s):
        out+=html.escape(s[pos:m.start()]); x=m[0]
        c='co' if x[0]=='#' or x[:2]=='//' or x[:3]=='"""' else 'st' if '"' in x else 'kw'
        out+=f'<span class={c}>{html.escape(x)}</span>'; pos=m.end()
    return out+html.escape(s[pos:])
def code(titre,s,lien=''): return f'<figure class=code><figcaption>{titre}{lien}<button type=button data-copy>Copier</button></figcaption><pre tabindex=0><code>{hl(s)}</code></pre></figure>'
parts=[];lec=[];cur=None
L=((D/'cours1.txt').read_text()+(D/'cours2.txt').read_text()).split('\n'); i=0
def ul(b):
    if b.get('ul'): b['h']+='<ul>'+''.join(f'<li>{x}</li>' for x in b['ul'])+'</ul>'; b['ul']=[]
while i<len(L):
    x=L[i]; i+=1
    if cur and not x.startswith('- '): ul(cur)
    if not x.strip(): continue
    if x.startswith('@part '): n,d=x[6:].split(' | '); parts.append([n,d,[]])
    elif x.startswith('# '):
        a,b,c=x[2:].split(' | '); cur=dict(id=a,nav=b,t=c,h='',ul=[],q=False); lec.append(cur); parts[-1][2].append(cur)
    elif re.match('(lead|but|prep): ',x): k,v=x.split(': ',1); cur[k]=inl(v)
    elif x.startswith('## '): cur['h']+=f'<h2>{inl(x[3:])}</h2>'
    elif x.startswith('- '): cur['ul'].append(inl(x[2:]))
    elif x.startswith('= '): cur['h']+=f'<div class=eq tabindex=0>{stash(x[2:],True)}</div>'
    elif x.startswith('> '): cur['h']+=f'<p class=note>{inl(x[2:])}</p>'
    elif x.startswith('? '):
        q,r=x[2:].split(' | ',1)
        if not cur['q'] and cur['id']!='examen': cur['h']+='<h2>As-tu compris ?</h2>'; cur['q']=True
        cur['h']+=f'<details class=quiz><summary>{inl(q)}</summary><div class=r>{inl(r)}</div></details>'
    elif x.startswith('@sim '): cur['h']+=f'<div class=sim data-sim={x[5:]}></div>'
    elif x.startswith('@flow '): cur['h']+='<ol class=flow>'+''.join('<li><b>%s</b>%s</li>'%tuple(inl(p) for p in c.split('::')) for c in x[6:].split(' | '))+'</ol>'
    elif x.startswith('@code '):
        n=x[6:]; cur['h']+=code(n,(D.parent/'code'/n).read_text().rstrip(),f'<a href="{REPO}/blob/main/code/{n}">Fichier</a>')
        o=subprocess.run(['python3',str(D.parent/'code'/n)],capture_output=True,text=True).stdout.rstrip() if n.endswith('.py') else ''
        if n.endswith('.py'): cur['h']+=f'<figure class=out><figcaption>Ce qui s’affiche</figcaption><pre tabindex=0>{html.escape(o)}</pre></figure>'
    elif x.startswith('@snippet '):
        s=[]
        while L[i]!='@end': s.append(L[i]); i+=1
        i+=1; cur['h']+=code(x[9:],'\n'.join(s))
    elif x.startswith('@table '):
        rows=[re.split(r' \|(?: |$)',x[7:])]
        while L[i]!='@end': rows.append(re.split(r' \|(?: |$)',L[i])); i+=1
        i+=1; n=len(rows[0]); assert all(len(r)<=n for r in rows),(rows)
        cur['h']+=f'<div class="tb{" wide" if n>3 else ""}"><table><thead><tr>'+''.join(f'<th>{inl(c)}</th>' for c in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{inl(c)}</td>' for c in r+['']*(n-len(r)))+'</tr>' for r in rows[1:])+'</tbody></table></div>'
    else: assert x[0]!='@',x; cur['h']+=f'<p>{inl(x)}</p>'
ul(cur)
nav='<a href="#accueil">Vue d’ensemble</a>'+''.join(f'<b>{p[0]}</b>'+''.join(f'<a href="#{l["id"]}" data-i={l["id"]}>{l["nav"]}</a>' for l in p[2]) for p in parts)
arts=''
for k,l in enumerate(lec):
    pv=f'<a class=btn href="#{lec[k-1]["id"]}">Précédente</a>' if k else ''
    nx=f'<a class="btn nx" href="#{lec[k+1]["id"]}">Suivante : {lec[k+1]["nav"]}</a>' if k+1<len(lec) else ''
    arts+=f'''<article id="l-{l["id"]}" hidden><div class="w les"><nav class="sb l" aria-label="Leçons">{nav}</nav><div class=tx><h1>{l["t"]}</h1><p class=lead>{l["lead"]}</p><dl class=cad><div><dt>À la fin, tu sauras</dt><dd>{l["but"]}</dd></div><div><dt>Avant de commencer</dt><dd>{l["prep"]}</dd></div></dl>{l["h"]}<div class=end><button type=button data-done={l["id"]}>Terminer la leçon</button>{pv}{nx}</div></div></div></article>\n'''
home=''.join(f'<section class=part><div><h3>{p[0]}</h3><p>{p[1]}</p></div><div class=ls>'+''.join(f'<a href="#{l["id"]}" data-i={l["id"]}>{l["nav"]}</a>' for l in p[2])+'</div></section>' for p in parts)
desc="Formation complète de théorie de la commande en français : modélisation, Laplace, stabilité, Bode, PID, numérique, espace d’état et LQR, avec simulateurs interactifs, programmes Python, exercices corrigés et trois projets."
P=f'''<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Théorie de commande</title>
<meta name="description" content="{desc}"><meta name="author" content="Yann">
<link rel="stylesheet" href="katex.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@600;700&family=Figtree:wght@400;600;700&family=JetBrains+Mono:wght@400;600&display=swap">
<style>{(D/'page.css').read_text()}</style></head><body>
<header class=bar><div class=w><a class=t href="#accueil">Théorie de commande</a><span class=n id=n></span><details class=menu id=menu><summary>Leçons</summary><nav class=l aria-label="Toutes les leçons">{nav}</nav></details></div></header>
<main><article id="l-accueil"><section class=hero><div class=w><div><h1>Apprendre à commander un système</h1><p>Pourquoi ce pendule tient debout, comment calculer la force qui le retient, et comment faire pareil avec un moteur, un four ou un robot.</p><a class=btn href="#boucle">Commencer la première leçon</a><small>Une formation de Yann, étudiant ingénieur en Robotique &amp; Cobotique</small></div>
<div class=pend><svg id=pend viewBox="0 0 600 325" role=img aria-label="Pendule inversé sur un chariot, tenu en équilibre par une boucle de commande"><path d="M60 270H540" stroke="#1d1918" stroke-width="6"/><path d="M60 255v30M540 255v30" stroke="#1d1918" stroke-width="6"/><path d="M300 262v16" stroke="#1d1918" stroke-width="3"/><g id=chariot><rect x="-48" y="222" width="96" height="34" fill="#1d1918"/><circle cx="-28" cy="259" r="10" fill="#645a56"/><circle cx="28" cy="259" r="10" fill="#645a56"/></g><line id=tige x1="300" y1="235" x2="300" y2="70" stroke="#00699c" stroke-width="9" stroke-linecap="round"/><circle id=masse cx="300" cy="70" r="21" fill="#f4603a" stroke="#1d1918" stroke-width="4"/><path id=fleche fill="none" stroke="#c8371a" stroke-width="5"/></svg><p id=pmsg></p><div><button type=button id=pousser>Pousser</button><button type=button id=couper>Couper la boucle</button><button type=button id=relever>Relever</button></div></div></div></section>
<div class="w parts"><h2>Les {len(lec)} leçons</h2><p>Un même moteur sert de fil conducteur, de la première équation au programme Arduino. Avance dans l’ordre : chaque leçon s’appuie sur la précédente.</p>{home}
<h2>Comment travailler</h2><ul><li>Bouge les curseurs avant de lire l’explication, et essaie de prévoir la courbe.</li><li>Refais chaque calcul sur papier, puis vérifie avec le programme Python.</li><li>Ouvre les réponses seulement après avoir écrit la tienne.</li><li>Garde le <a href="#memo">formulaire</a> à portée de main, et termine par l’<a href="#examen">examen corrigé</a>.</li></ul>
<h2>Ce qu’il te faut</h2><p>Un navigateur pour les leçons. Python avec <code>pip install numpy scipy control</code> pour les programmes. Un Arduino et un moteur à codeur pour le projet 1 seulement.</p></div></article>
{arts}</main><footer><div class=w><p>Formation Théorie de commande, par Yann.</p><p><a href="{REPO}">Code source et programmes</a></p></div></footer>
<script>
{(D/'page.js').read_text()}</script></body></html>'''
js='const k=require("katex");const a=JSON.parse(require("fs").readFileSync(0));console.log(JSON.stringify(a.map(([t,d])=>k.renderToString(t.replace(/([0-9]),([0-9])/g,"$1{,}$2"),{displayMode:d,throwOnError:true,strict:false,output:"html"}))))'
r=subprocess.run(['node','-e',js],input=json.dumps(maths),capture_output=True,text=True,cwd=D); assert r.returncode==0,r.stderr[-800:]
R=json.loads(r.stdout); P=re.sub('\x01(\\d+)\x02',lambda m:R[int(m[1])],P)
(D.parent/'index.html').write_text(P); print(len(lec),'leçons',len(maths),'formules',len(P)//1024,'Ko')
