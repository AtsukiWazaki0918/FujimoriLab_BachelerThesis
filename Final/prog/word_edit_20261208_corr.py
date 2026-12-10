import re, sys
sys.path.insert(0,'/home/claude/docx'); sys.path.insert(0,'/home/claude/rev')
from omml import r, p, sub, sup, frac, nsum, par, eqpara, CTRL, inline
import content

U='/home/claude/rev/un'; x=open(f'{U}/word/document.xml',encoding='utf8').read()
B0=x.find('<w:sectPr', x.find('TOC \\o'))
src=open('/home/claude/rev/edit3.py',encoding='utf8').read()
exec(src[src.index('def ptext'):src.index("RP='<w:rPr>")])
# 1. 既存の式(4.7)（オゾンの差）を式(4.8)に
def renum(par_, new):
    k=par_.rfind('<m:d>'); e1=par_.find('<m:e>',k); e2=par_.find('</m:e>',e1)
    return par_[:e1+5]+'<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t>'+new+'</m:t></m:r>'+par_[e2:]
cnt=0
for s,e in reversed(paras()):
    pp=x[s:e]
    if '<m:oMathPara>' not in pp: continue
    t=re.sub('<[^>]+>','',pp[pp.find('<m:oMathPara>'):])
    if t.split('#')[-1].strip().strip('()')=='4.7': x=x[:s]+renum(pp,'4.8')+x[e:]; cnt+=1
assert cnt==1
rep('式(4.7)','式(4.8)')
# 2. 相関係数の定義（式(4.7)）を回帰の説明の後に加える
def bar(e): return f'<m:bar><m:barPr><m:pos m:val="top"/>{CTRL}</m:barPr><m:e>{e}</m:e></m:bar>'
def sqrt(e): return f'<m:rad><m:radPr><m:degHide m:val="1"/>{CTRL}</m:radPr><m:deg/><m:e>{e}</m:e></m:rad>'
def sk(e): return f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/>{CTRL}</m:naryPr><m:sub>{r("k=1")}</m:sub><m:sup>{r("n")}</m:sup><m:e>{e}</m:e></m:nary>'
uk, vk = sub(r('u'),r('k')), sub(r('v'),r('k'))
ub, vb = bar(r('u')), bar(r('v'))
num = sk(par(uk+r('-')+ub)+par(vk+r('-')+vb))
den = sqrt(sk(sup(par(uk+r('-')+ub),p('2'))) + sk(sup(par(vk+r('-')+vb),p('2'))))
eq = eqpara(r('ρ=')+frac(num,den), '4.7')
content.S.update({'rho':r('ρ'),'uk':uk,'vk':vk,'ub':ub,'vb':vb,'k':r('k')})
T=content.T
newp = T('　回帰直線への点の集まり具合は、ピアソンの相関係数$rho$で表した（式(4.7)）。') + eq + \
       T('ここで、$uk$は点$k$の外生収量の変化率、$vk$は点$k$の各指標の変化率、$ub$、$vb$はそれらの平均、$n$は点の数である。$rho$は−1から1の値をとり、絶対値が1に近いほど点が回帰直線の周りに集まっていることを表す。')
s,e=find_par('ここで、b は傾き') if False else (None,None)
hits=[(s,e) for s,e in paras() if plain(s,e).startswith('ここで、') and '傾き' in plain(s,e) and '切片' in plain(s,e)]
assert len(hits)==1, len(hits)
s,e=hits[0]; x=x[:e]+newp+x[e:]
# 3. 本文
rep('表4.1は、図4.12の各指標について式(4.6)による回帰の結果を示す。','表4.1は、図4.12の各指標について式(4.6)による回帰の結果と式(4.7)による相関係数を示す。')
rep('これらの指標では、点は回帰直線の周りに集まっていた。','相関係数は最終収量で1.00、生産者価格で−0.91、収穫面積で−0.81、生産量で0.85であり、いずれも絶対値が0.8以上であった。')
rep('いずれも点のばらつきが大きく、外生収量の変化率との関係は弱かった。','相関係数は消費量で0.62、純輸入量で−0.36であり、外生収量の変化率との関係は他の指標より弱かった。')
rep('の回帰結果（国×流域×品目、式(4.6)）','の回帰結果と相関係数（国×流域×品目、式(4.6)、式(4.7)）')
# 4. 表に相関係数の列を加える
i=x.find('<w:tbl>', x.find('の回帰結果と相関係数')); j=x.find('</w:tbl>',i)+8
rows=[('最終収量','1.00','−0.01','1.00','1.00','3,771'),('生産者価格','−0.41','−0.67','0.83','−0.91','3,771'),('収穫面積','−0.45','−1.18','0.66','−0.81','3,771'),
      ('生産量','0.50','−1.53','0.72','0.85','3,771'),('消費量','0.11','0.38','0.38','0.62','3,765'),('純輸入量','−0.41','3.10','0.13','−0.36','3,771')]
hdr=['指標','傾き b','切片 a','決定係数 R²','相関係数 ρ','点の数 n']
W=[1813,1480,1480,1480,1480,1480]
old=x[i:j]
def cell(t,w,borders=''):
    tb=f'<w:tcBorders>{borders}</w:tcBorders>' if borders else ''
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{tb}</w:tcPr><w:p><w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:hint="eastAsia"/></w:rPr><w:t>{t}</w:t></w:r></w:p></w:tc>'
TOPB='<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
tp=old[:old.index('<w:tblGrid>')]
tbl=(tp+'<w:tblGrid>'+''.join(f'<w:gridCol w:w="{w}"/>' for w in W)+'</w:tblGrid>'
     '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>'+''.join(cell(h,w,TOPB) for h,w in zip(hdr,W))+'</w:tr>'
     +''.join('<w:tr><w:trPr><w:cantSplit/></w:trPr>'+''.join(cell(t,w,'<w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>' if k==0 else '') for t,w in zip(rw,W))+'</w:tr>' for k,rw in enumerate(rows))
     +'</w:tbl>')
x=x[:i]+tbl+x[j:]
open(f'{U}/word/document.xml','w',encoding='utf8').write(x); print('ok')
