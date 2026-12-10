import re, shutil, sys
sys.path.insert(0,'/home/claude/docx')
from content import T
from PIL import Image
U='/home/claude/rev/un'; OUTP='/home/claude/Final/output'
x=open(f'{U}/word/document.xml',encoding='utf8').read()
rels=open(f'{U}/word/_rels/document.xml.rels',encoding='utf8').read()
b0=x.find('<w:sectPr', x.find('TOC \\o'))
ch4=x.find('結果及び考察</w:t>', b0)
# 1. 第4章の図番号を 4.2 以降 +2
body=x[ch4:]
def bump(m):
    n=int(m.group(1)); return f'図4.{n+2}' if n>=2 else m.group(0)
body2=re.sub(r'図4\.(\d+)', bump, body)
print('renumbered refs:', sum(1 for m in re.finditer(r'図4\.(\d+)', body) if int(m.group(1))>=2))
x=x[:ch4]+body2
# 2. 見出しと冒頭の文
def rep(a,b):
    global x
    assert x.count(a)>=1,(a,x.count(a)); x=x.replace(a,b)
rep('>4.1.1 世界全体の農業経済指標の推移<','>4.1.1 農業経済指標の推移<')
rep('本節では、AIM-ALPHAによる2050年までの推計結果を、世界全体の推移、','本節では、AIM-ALPHAによる2050年までの推計結果を、農業経済指標の推移、')
# 3. 画像段落
def image(fn, rid, did):
    global rels
    shutil.copy(f'{OUTP}/{fn}', f'{U}/word/media/wz_{fn}')
    rels=rels.replace('</Relationships>',f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/wz_{fn}"/></Relationships>')
    w,h=Image.open(f'{OUTP}/{fn}').size; cx=5759450; cy=int(cx*h/w)
    return ('<w:p><w:pPr><w:pStyle w:val="11"/><w:keepNext/><w:jc w:val="center"/></w:pPr><w:r><w:rPr><w:noProof/></w:rPr>'
      f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
      f'<wp:docPr id="{did}" name="図 {did}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
      '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
      f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{did}" name="{fn}"/><pic:cNvPicPr/></pic:nvPicPr>'
      f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
      f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')
RP='<w:rPr><w:rFonts w:hint="eastAsia"/><w:szCs w:val="28"/></w:rPr>'
def cap(t): return f'<w:p><w:pPr><w:pStyle w:val="11"/><w:keepLines/><w:jc w:val="center"/></w:pPr><w:r>{RP}<w:t xml:space="preserve">{t}</w:t></w:r></w:p>'
BL='<w:p><w:pPr><w:pStyle w:val="11"/></w:pPr></w:p>'
A=[T('　図4.2は、AgMIPの13地域について、BaselineとRCP7.0における生産者価格と収穫面積の推移を2015年から2050年まで5年ごとに示す。各地域の値は一次作物13品目について集計した。'),
 T('　地域の生産者価格のRCP7.0のBaselineに対する差は、その他アジア（2050年に5.5%）とインド（0.4%）を除く全ての地域で負であり、2025年以降、年とともに広がった。2050年の差はブラジル（−6.1%）、欧州（−4.7%）、オーストラリア・ニュージーランド（−4.5%）、カナダ（−4.3%）、旧ソ連（−3.9%）、アメリカ合衆国（−3.6%）で大きく、中東・北アフリカ（−2.6%）、東南アジア（−2.4%）、その他の米州（−1.7%）、中国（−1.7%）、サブサハラアフリカ（−1.1%）で小さかった。Baselineの生産者価格は、ブラジル、その他の米州、欧州、中東・北アフリカ、サブサハラアフリカ、その他アジア、オーストラリア・ニュージーランドで2050年まで上昇し、旧ソ連（2020年）、カナダ（2025年）、中国（2025年）、アメリカ合衆国（2030年）、インド（2035年）、東南アジア（2040年）では括弧内の年に最大となった後に低下した。RCP7.0では、カナダ（2020年）、アメリカ合衆国（2025年）、ブラジル（2025年）、東南アジア（2035年）で最大となる年がBaselineより早まった。'),
 T('　地域の収穫面積の差は、その他アジア（2050年に2.6%）を除く全ての地域で負であり、2025年以降、年とともに広がった。2050年の差はオーストラリア・ニュージーランド（−7.6%）、カナダ（−7.5%）、アメリカ合衆国（−6.2%）、欧州（−5.8%）、旧ソ連（−5.6%）、中東・北アフリカ（−4.5%）、ブラジル（−3.9%）で大きく、その他の米州（−2.5%）、東南アジア（−2.2%）、中国（−1.8%）、インド（−1.6%）、サブサハラアフリカ（−1.1%）で小さかった。Baselineの収穫面積は、その他の米州、欧州、中東・北アフリカ、サブサハラアフリカ、その他アジアで2050年まで増加し、中国では2015年から減少を続けた。アメリカ合衆国、カナダ、ブラジル、旧ソ連（いずれも2020年）、インド（2035年）、オーストラリア・ニュージーランド（2035年）、東南アジア（2040年）では括弧内の年に最大となった後に減少した。RCP7.0では、オーストラリア・ニュージーランド（2025年）、中東・北アフリカ（2040年）、その他の米州（2045年）で最大となる年がBaselineより早まった。')]
B=[T('　図4.3は、作物7区分について、BaselineとRCP7.0における世界全体の生産者価格と収穫面積の推移を2015年から2050年まで5年ごとに示す。'),
 T('　作物区分の生産者価格のRCP7.0のBaselineに対する差は、粗粒穀物と甘味資源作物で正、その他の作物区分で負であり、2025年以降、年とともに広がった。2050年の差は小麦（−5.1%）、油糧種子（−4.1%）、その他の作物（−2.9%）、イモ類・豆類・ナッツ類・野菜・果物（−2.6%）、米（−2.3%）で負、甘味資源作物（1.9%）、粗粒穀物（1.4%）で正であった。Baselineの生産者価格は、油糧種子とイモ類・豆類・ナッツ類・野菜・果物で2050年まで上昇し、粗粒穀物では2015年の値が最大であった。米（2020年）、小麦（2030年）、その他の作物（2035年）、甘味資源作物（2040年）では括弧内の年に最大となった後に低下した。RCP7.0では、小麦（2025年）、その他の作物（2030年）、油糧種子（2045年）で最大となる年がBaselineより早まり、甘味資源作物では2050年まで上昇した。'),
 T('　作物区分の収穫面積の差は、甘味資源作物（2050年に2.1%）と粗粒穀物（1.0%）で正、小麦（−7.7%）、油糧種子（−5.2%）、その他の作物（−3.3%）、イモ類・豆類・ナッツ類・野菜・果物（−3.0%）、米（−2.1%）で負であり、2025年以降、年とともに広がった。Baselineの収穫面積は、油糧種子、イモ類・豆類・ナッツ類・野菜・果物、その他の作物で2050年まで増加し、粗粒穀物（2030年）、米（2035年）、小麦（2045年）、甘味資源作物（2045年）では括弧内の年に最大となった後に減少した。RCP7.0では、小麦（2025年）、米（2030年）、油糧種子（2040年）で最大となる年がBaselineより早まり、甘味資源作物では2050年まで増加した。')]
new = ''.join(A) + image('fig4-2_ts_region.png','rIdWZ301',7301) + cap('図4.2　AgMIP 13地域別の生産者価格と収穫面積の推移（上：生産者価格、下：収穫面積、作物13品目の合計、2015〜2050年）') + BL \
    + ''.join(B) + image('fig4-3_ts_crop.png','rIdWZ302',7302) + cap('図4.3　作物区分別の世界全体の生産者価格と収穫面積の推移（上：生産者価格、下：収穫面積、2015〜2050年）') + BL
# 図4.1 のキャプション段落の後（4.1.2 の見出しの前）に入れる
i=x.find('4.1.2 作物別・地域別の気候変動影響', ch4); s=max(x.rfind('<w:p ',0,i), x.rfind('<w:p>',0,i))
x=x[:s]+new+x[s:]
open(f'{U}/word/document.xml','w',encoding='utf8').write(x)
open(f'{U}/word/_rels/document.xml.rels','w',encoding='utf8').write(rels)
print('ok')
