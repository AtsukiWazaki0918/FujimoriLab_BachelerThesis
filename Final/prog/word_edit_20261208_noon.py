import re, sys, shutil
sys.path.insert(0,'/home/claude/docx')
from content import T
U='/home/claude/rev/un'; x=open(f'{U}/word/document.xml',encoding='utf8').read()
B0=x.find('<w:sectPr', x.find('TOC \\o'))
def ptext(p): return re.sub(r'<w:instrText[^>]*>.*?</w:instrText>','',re.sub(r'<m:oMath>.*?</m:oMath>','■',p,flags=re.S),flags=re.S)
def paras(lo=B0, hi=None):
    hi=hi or len(x)
    return [(lo+m.start(),lo+m.end()) for m in re.finditer(r'<w:p\b[^>]*>(?:(?!</w:p>).)*</w:p>', x[lo:hi], flags=re.S)]
def plain(s,e): return re.sub('<[^>]+>','',ptext(x[s:e])).strip()
def find_par(prefix, lo=B0):
    hits=[(s,e) for s,e in paras(lo) if plain(s,e).lstrip('　 ').startswith(prefix)]
    assert len(hits)==1,(prefix,len(hits)); return hits[0]
def replace_par(prefix, new):
    global x
    s,e=find_par(prefix); x=x[:s]+new+x[e:]
def rep(a,b,n=1):
    """段落内で run に分かれた文字列も置き換える（最初の w:t に新しい文字列を入れ、残りの部分を削る）"""
    global x
    if x.count(a)==n: x=x.replace(a,b); return
    hits=0
    for s,e in reversed(paras(0)):
        p=x[s:e]
        if a not in ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', p)): continue
        ts=[(m.start(2),m.end(2),m.group(2)) for m in re.finditer(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)', p)]
        full=''.join(t for _,_,t in ts)
        k=full.find(a)
        while k>=0:
            hits+=1
            pos=0; edits=[]
            for (s2,e2,t) in ts:
                lo,hi=pos,pos+len(t); pos=hi
                if hi<=k or lo>=k+len(a): continue
                a0=max(k,lo)-lo; a1=min(k+len(a),hi)-lo
                newt=t[:a0]+(b if lo<=k<hi else '')+t[a1:]
                edits.append((s2,e2,newt))
            for s2,e2,nt in reversed(edits): p=p[:s2]+nt+p[e2:]
            ts=[(m.start(2),m.end(2),m.group(2)) for m in re.finditer(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)', p)]
            full=''.join(t for _,_,t in ts); k=full.find(a, k+len(b))
        x=x[:s]+p.replace('<w:t>','<w:t xml:space="preserve">') if False else x[:s]+p+x[e:]
    assert hits==n,(a[:40],hits)
RP='<w:rPr><w:rFonts w:hint="eastAsia"/><w:szCs w:val="28"/></w:rPr>'
# ---- 第3章
rep('AgMIPのサブプロジェクトであるGGCMI第3期','AgMIP（Agricultural Model Intercomparison and Improvement Project：農業モデル相互比較・改善プロジェクト）のサブプロジェクトであるGGCMI第3期')
a='食料生産は13種の一次作物、6種の畜産物、4種の加工品に分類される。'
rep(a,a+'本研究では、一次作物13品目をAgMIPの品目区分に従って小麦、米、粗粒穀物、油糧種子、甘味資源作物、イモ類・豆類・ナッツ類・野菜・果物、その他の作物の作物7区分にまとめ、13品目の合計をAgMIPの作物合計とする。地域もAgMIPの13地域区分を用いる。')
# ---- 4.1 冒頭
rep('外生収量の変化に対する各指標の応答、生産量の変化の要因分解、カロリー摂取量の変化','生産量の変化の要因分解、外生収量の変化に対する各指標の応答、カロリー摂取量の変化')
# ---- 4.1.1
rep('3.4%（1.50 t/ha）','3.4%（0.25 t/ha）')
replace_par('図4.2は、AgMIPの13地域について', T('　図4.2は、AgMIPの13地域について、BaselineとRCP7.0における生産者価格と収穫面積の推移を2015年から2050年まで5年ごとに示したものである。各地域の値は一次作物13品目について集計した。左上の世界全体（World）の推移は図4.1と同じである。'))
replace_par('地域の生産者価格のRCP7.0のBaselineに対する差', T('　地域の生産者価格は、全ての地域で2020年まで両シナリオが一致し、2025年以降にRCP7.0とBaselineの差が年とともに広がった。RCP7.0の値は、その他アジアではBaselineより高く、インドではBaselineとほぼ同じで、それ以外の地域ではBaselineより低く推移した。Baselineで2050年まで上昇を続けた地域のうち、ブラジルではRCP7.0で2025年以降に横ばいから低下に転じ、欧州、中東・北アフリカ、オーストラリア・ニュージーランドではRCP7.0で上昇が緩やかになった。Baselineで途中から低下した地域のうち、アメリカ合衆国、カナダ、東南アジアではRCP7.0で低下の始まりが早まり、旧ソ連と中国ではRCP7.0で低下が急になった。'))
replace_par('地域の収穫面積の差は', T('　地域の収穫面積も、2025年以降にRCP7.0とBaselineの差が年とともに広がり、RCP7.0の値はその他アジアを除く全ての地域でBaselineより小さく推移した。Baselineで2050年まで増加を続けた欧州、中東・北アフリカ、その他の米州では、RCP7.0で増加が鈍り、2030年以降ほぼ横ばいとなった。Baselineで2020年以降減少したアメリカ合衆国、カナダ、ブラジル、旧ソ連では、RCP7.0で減少が急になった。オーストラリア・ニュージーランドでは、Baselineで2035年まで増加したのに対し、RCP7.0では2025年以降に減少した。サブサハラアフリカ、中国、インドでは、両シナリオの推移の差は小さかった。'))
replace_par('図4.3は、作物7区分について', T('　図4.3は、作物7区分について、BaselineとRCP7.0における世界全体の生産者価格と収穫面積の推移を2015年から2050年まで5年ごとに示したものである。左上の全作物（All crops）の推移は図4.1と同じである。'))
replace_par('作物別にみた生産者価格', T('　作物区分の生産者価格も、2025年以降にRCP7.0とBaselineの差が年とともに広がった。RCP7.0の値は、粗粒穀物と甘味資源作物でBaselineより高く、他の作物区分でBaselineより低く推移した。Baselineで2050年まで上昇を続けた油糧種子とイモ類・豆類・ナッツ類・野菜・果物では、RCP7.0で上昇が緩やかになり、油糧種子では2035年以降ほぼ横ばいとなった。Baselineで途中から低下した小麦とその他の作物では、RCP7.0で低下の始まりがそれぞれ2030年から2025年、2035年から2030年に早まった。米と粗粒穀物は両シナリオで低下傾向にあり、甘味資源作物はRCP7.0で2050年まで上昇を続けた。'))
replace_par('作物別にみた収穫面積の差は', T('　作物区分の収穫面積では、小麦でRCP7.0とBaselineの差が最も早く大きく広がり、Baselineで2045年まで増加したのに対し、RCP7.0では2025年以降に減少した。米と油糧種子でもRCP7.0で最大となる年が早まり（米は2035年から2030年、油糧種子は2050年から2040年）、その後減少した。イモ類・豆類・ナッツ類・野菜・果物とその他の作物は両シナリオで増加を続けたが、RCP7.0で増加が緩やかになった。粗粒穀物と甘味資源作物では、RCP7.0の値がBaselineより大きく推移した。'))
# ---- 4.1.2
replace_par('世界全体の外生収量の変化率は', T('　世界全体では、外生収量は粗粒穀物を除く全ての作物区分で増加し（小麦で9%程度、その他の作物区分で1〜6%程度）、粗粒穀物で1%程度減少した。生産者価格と収穫面積は、粗粒穀物と甘味資源作物を除く作物区分で低下・減少した。生産量と消費量の変化は、各作物区分で±2%程度であった。'))
C={
'小麦（図4.4）':'　小麦（図4.4）の外生収量は、欧州、北米、オーストラリアなどの高緯度地域を中心に、日本、インド、アフリカ大陸の北東部も含めた多くの地域で増加し（地域の中央値で10〜20%程度）、減少したのはパキスタン周辺、サウジアラビア周辺、南アフリカ周辺、メキシコ周辺など一部に限られた。生産者価格はパキスタンとサウジアラビアを除く全ての国で低下し（5%程度）、収穫面積はパキスタンを除く全ての国で減少した（8%程度）。これには南アフリカ、メキシコなど外生収量が減少した国も含まれる。生産量が増加したのは欧州、アメリカ合衆国、インド、日本、オーストラリアなどに限られた。消費量はほぼ全ての国で増加したが、変化は1%程度と小さかった。純輸入量はサブサハラアフリカ、東南アジア、中東・北アフリカなどで増加し、欧州、アメリカ合衆国、オーストラリアなどで減少した。',
'米（図4.5）':'　米（図4.5）の外生収量は、アメリカ合衆国、東南アジア、中南米、中国などで増加し（地域の中央値で4〜14%程度）、イラン、イラク、アフガニスタンなどの中東から中央アジアにかけての地域、インド、スペイン、ポルトガル、オーストラリアなどで減少した。生産者価格はインド、イラン、バングラデシュ、アフガニスタンなど一部の国を除いて低下し（2%程度）、収穫面積はほぼ全ての国で減少した（3%程度）。生産量はアメリカ合衆国、東南アジア、中南米などで増加し、中東、中央アジア、南アジア、南欧などで減少した。消費量の変化は1%未満と小さかった。純輸入量は旧ソ連、中東・北アフリカ、南アジアなどで増加し、アメリカ合衆国、東南アジアなどで減少した。',
'粗粒穀物（図4.6）':'　粗粒穀物（図4.6）の外生収量は、他の作物区分と異なり多くの地域で減少し、西アフリカ、南アジア、東南アジア、中米などの低緯度地域で減少幅が大きかった（地域の中央値で−5〜−12%程度）。増加したのは欧州、北米、オーストラリア・ニュージーランド、ペルー、エクアドル、アンゴラ、エチオピアなどであった。生産者価格は外生収量が減少した低緯度地域で上昇し（最大で7%程度）、外生収量が増加した地域で低下した。収穫面積も同様に、低緯度地域で増加し、外生収量が増加した地域で減少した。生産量は外生収量が増加した地域で増加し、低緯度地域で減少した（±3%程度）。消費量の変化は±0.5%程度と小さかった。純輸入量は低緯度地域で増加し、外生収量が増加した地域で減少した。',
'油糧種子（図4.7）':'　油糧種子（図4.7）の外生収量は、北米、欧州、東南アジア、オーストラリア・ニュージーランドを中心に多くの地域で増加し（地域の中央値で10〜17%程度）、減少したのはブラジル、メキシコ、パキスタン、ボツワナなど一部に限られた。生産者価格と収穫面積は、パキスタンなど一部の国を除くほぼ全ての国で低下・減少した（それぞれ4%程度、5%程度）。生産量は北米、欧州、東南アジアなどで増加し、ブラジル、メキシコ、南アジア、アフリカなどで減少した。消費量の変化は±2%程度であった。純輸入量はブラジル、中国などで増加し、アメリカ合衆国、欧州、カナダで減少した。',
'甘味資源作物（図4.8）':'　甘味資源作物（図4.8）の外生収量は、ブラジル、欧州、北米、旧ソ連などで増加し（地域の中央値で7〜16%程度）、インド、東南アジア、西アフリカ、中米などの低緯度地域で減少した（−5〜−17%程度）。生産者価格と収穫面積は、外生収量が減少した低緯度地域で上昇・増加し（インドでそれぞれ12%程度、13%程度）、外生収量が増加した地域で低下・減少した。生産量は外生収量が増加した地域で増加し、インドと東南アジアで6%程度減少した。消費量はブラジル、欧州、北米などで増加し、インドと東南アジアで5%程度減少した。',
'イモ類・豆類・ナッツ類・野菜・果物（図4.9）':'　イモ類・豆類・ナッツ類・野菜・果物（図4.9）の外生収量は、北米、欧州、東南アジアを中心にほぼ全ての地域で増加し（地域の中央値で10〜17%程度）、減少したのはパキスタン、サウジアラビア、メキシコ、北アフリカ、南部アフリカの一部に限られた。生産者価格と収穫面積は、これらの国を除くほぼ全ての国で低下・減少した（それぞれ3%程度、4%程度）。生産量は北米、欧州、東南アジアなどで増加し、外生収量が減少した国やブラジルなどで減少した。消費量は全ての地域で1%程度増加した。純輸入量は中国などで増加し、北米と欧州で減少した。',
'その他の作物（図4.10）':'　その他の作物（図4.10）は、コーヒー、茶、カカオなどの嗜好作物と、こしょうなどの香辛料からなる。外生収量は、欧州、オーストラリア、カナダ、東南アジアを中心にほぼ全ての地域で増加し（地域の中央値で10〜19%程度）、減少したのはパキスタン、ブラジルなど一部に限られた。生産者価格と収穫面積は、パキスタン、南アフリカなど一部の国を除くほぼ全ての国で低下・減少した（それぞれ3%程度）。生産量は欧州、オーストラリア、東南アジアなどで増加し、ブラジル、パキスタン、アフリカの一部などで減少した。消費量は全ての地域で2%程度増加した。純輸入量は東南アジアを除く全ての地域で増加した。',
}
for k,v in C.items(): replace_par(k, T(v))
# ---- 散布図の結果を定性的な記述と表に置き換える
for pre in ['外生収量の変化率は3,771点','最終収量の変化率は外生収量','生産者価格と収穫面積の変化率は、外生収量','生産量の変化率は外生収量の変化率と同じ']:
    s,e=find_par(pre); x=x[:s]+x[e:]
NEWSC=T('　表4.1は、図4.12の各指標について式(4.6)による回帰の結果を示す。外生収量の増加に伴って、最終収量は外生収量とほぼ同じ割合で増加し、生産者価格と収穫面積は低下・減少し、生産量は増加した。これらの指標では、点は回帰直線の周りに集まっていた。') + \
      T('　消費量は外生収量の増加に伴ってわずかに増加し、純輸入量は減少する傾向を示したが、いずれも点のばらつきが大きく、外生収量の変化率との関係は弱かった。')
replace_par('消費量と純輸入量の変化率は', NEWSC)
# 表4.1（中間報告と同じ三線表）
rows=[('最終収量','1.00','−0.01','1.00','3,771'),('生産者価格','−0.41','−0.67','0.83','3,771'),('収穫面積','−0.45','−1.18','0.66','3,771'),
      ('生産量','0.50','−1.53','0.72','3,771'),('消費量','0.11','0.38','0.38','3,765'),('純輸入量','−0.41','3.10','0.13','3,771')]
W=[1613,1900,1900,1900,1900]
def cell(t,w,borders=''):
    tb=f'<w:tcBorders>{borders}</w:tcBorders>' if borders else ''
    return f'<w:tc><w:tcPr><w:tcW w:w="{w}" w:type="dxa"/>{tb}</w:tcPr><w:p><w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:hint="eastAsia"/></w:rPr><w:t>{t}</w:t></w:r></w:p></w:tc>'
TOPB='<w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
hdr=['指標','傾き b','切片 a','決定係数 R²','点の数 n']
tbl=('<w:tbl><w:tblPr><w:tblStyle w:val="af6"/><w:tblW w:w="9213" w:type="dxa"/><w:tblBorders><w:top w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:bottom w:val="single" w:sz="8" w:space="0" w:color="000000"/><w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:insideH w:val="none" w:sz="4" w:space="0" w:color="auto"/><w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/></w:tblBorders><w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
     '<w:tblGrid>'+''.join(f'<w:gridCol w:w="{w}"/>' for w in W)+'</w:tblGrid>'
     '<w:tr><w:trPr><w:cantSplit/><w:tblHeader/></w:trPr>'+''.join(cell(h,w,TOPB) for h,w in zip(hdr,W))+'</w:tr>'
     +''.join('<w:tr><w:trPr><w:cantSplit/></w:trPr>'+''.join(cell(t,w,'<w:top w:val="single" w:sz="4" w:space="0" w:color="auto"/>' if i==0 else '') for t,w in zip(r,W))+'</w:tr>' for i,r in enumerate(rows))
     +'</w:tbl>')
cap=('<w:p><w:pPr><w:pStyle w:val="11"/><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:rFonts w:ascii="ＭＳ 明朝" w:hAnsi="ＭＳ 明朝" w:hint="eastAsia"/></w:rPr><w:t>表</w:t></w:r><w:r><w:t>4.1</w:t></w:r>'
     '<w:r><w:rPr><w:rFonts w:ascii="ＭＳ 明朝" w:hAnsi="ＭＳ 明朝" w:hint="eastAsia"/></w:rPr><w:t xml:space="preserve"> 2050年における外生収量の変化率に対する各指標の変化率の回帰結果（国×流域×品目、式(4.6)）</w:t></w:r></w:p>')
BL='<w:p><w:pPr><w:pStyle w:val="11"/></w:pPr></w:p>'
s,e=find_par('図4.11　2050年における外生収量の変化率に対する')
x=x[:e]+BL+cap+tbl+BL+x[e:]
# ---- 4.1.3 と 4.1.4 を入れ替え、図番号・式番号を付け替える
hs=[find_par(h)[0] for h in ['4.1.3 外生収量の変化に対する各指標の応答','4.1.4 生産量の変化の要因分解','4.1.5 カロリー摂取量の変化']]
A=x[hs[0]:hs[1]]; Bk=x[hs[1]:hs[2]]
def renum_block(blk, figmap, eqmap):
    for a,b in figmap.items(): blk=blk.replace(a,'@@'+b)
    for a,b in eqmap.items(): blk=blk.replace('式('+a+')','@@式('+b+')')
    def fix(m):
        par=m.group(0); t=re.sub('<[^>]+>','',par[par.find('<m:oMathPara>'):])
        if '#' not in t: return par
        n=t.split('#')[-1].strip().strip('()')
        if n not in eqmap: return par
        k=par.rfind('<m:d>'); e1=par.find('<m:e>',k); e2=par.find('</m:e>',e1)
        return par[:e1+5]+'<m:r><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t>'+eqmap[n]+'</m:t></m:r>'+par[e2:]
    blk=re.sub(r'<w:p\b[^>]*>(?:(?!</w:p>).)*?<m:oMathPara>.*?</w:p>', fix, blk, flags=re.S)
    return blk.replace('@@','')
A=renum_block(A, {'図4.11':'図4.12'}, {'4.3':'4.6'}).replace('>4.1.3 外生収量の変化に対する各指標の応答<','>4.1.4 外生収量の変化に対する各指標の応答<')
Bk=renum_block(Bk, {'図4.12':'図4.11'}, {'4.4':'4.3','4.5':'4.4','4.6':'4.5'}).replace('>4.1.4 生産量の変化の要因分解<','>4.1.3 生産量の変化の要因分解<')
assert '4.1.4 外生収量' in A and '4.1.3 生産量' in Bk
x=x[:hs[0]]+Bk+A+x[hs[2]:]
open(f'{U}/word/document.xml','w',encoding='utf8').write(x)
for f in ['fig4-2_ts_region.png','fig4-3_ts_crop.png']: shutil.copy('/home/claude/Final/output/'+f, f'{U}/word/media/wz_'+f)
print('ok')
