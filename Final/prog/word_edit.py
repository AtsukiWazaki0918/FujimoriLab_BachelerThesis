import re, os, shutil, sys
sys.path.insert(0,'/home/claude/docx')
from content import SEC
from PIL import Image
U='/home/claude/docx/un'; OUTP='/home/claude/Final/output'
x=open(f'{U}/word/document.xml',encoding='utf8').read()

# ---------- 1. 第4章 4.1 の中身を差し替える
def para(text, kind='body'):
    if kind=='body':
        return ('<w:p><w:pPr><w:pStyle w:val="11"/></w:pPr><w:r><w:rPr><w:rFonts w:hint="eastAsia"/><w:szCs w:val="28"/></w:rPr>'
                f'<w:t xml:space="preserve">{text}</w:t></w:r></w:p>')
    if kind=='blank':
        return '<w:p><w:pPr><w:pStyle w:val="11"/></w:pPr></w:p>'
    if kind=='cap':
        return ('<w:p><w:pPr><w:pStyle w:val="11"/><w:keepLines/><w:jc w:val="center"/><w:rPr><w:szCs w:val="28"/></w:rPr></w:pPr>'
                f'<w:r><w:rPr><w:rFonts w:hint="eastAsia"/><w:szCs w:val="28"/></w:rPr><w:t xml:space="preserve">{text}</w:t></w:r></w:p>')
bmid=[900]
def heading(text, lvl):
    bmid[0]+=1; b=bmid[0]
    return ('<w:p><w:pPr><w:pStyle w:val="11"/><w:outlineLvl w:val="%d"/><w:rPr><w:b/><w:bCs/><w:szCs w:val="28"/></w:rPr></w:pPr>'
            '<w:bookmarkStart w:id="%d" w:name="_TocWZ%d"/><w:r><w:rPr><w:rFonts w:ascii="ＭＳ 明朝" w:hAnsi="ＭＳ 明朝" w:hint="eastAsia"/><w:b/><w:bCs/><w:szCs w:val="28"/></w:rPr>'
            '<w:t>%s</w:t></w:r><w:bookmarkEnd w:id="%d"/></w:p>') % (lvl, b, b, text, b)

rels=open(f'{U}/word/_rels/document.xml.rels',encoding='utf8').read()
rid=[100]; did=[7000]
def image(fn):
    rid[0]+=1; did[0]+=1; r=f'rIdWZ{rid[0]}'
    shutil.copy(f'{OUTP}/{fn}', f'{U}/word/media/wz_{fn}')
    global rels
    rels=rels.replace('</Relationships>',f'<Relationship Id="{r}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/wz_{fn}"/></Relationships>')
    w,h=Image.open(f'{OUTP}/{fn}').size
    cx=5759450; cy=int(cx*h/w)
    return ('<w:p><w:pPr><w:pStyle w:val="11"/><w:keepNext/><w:jc w:val="center"/><w:rPr><w:szCs w:val="24"/></w:rPr></w:pPr><w:r><w:rPr><w:noProof/><w:szCs w:val="24"/></w:rPr>'
      f'<w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/><wp:effectExtent l="0" t="0" r="0" b="0"/>'
      f'<wp:docPr id="{did[0]}" name="図 {did[0]}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
      '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
      f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="{did[0]}" name="{fn}"/><pic:cNvPicPr/></pic:nvPicPr>'
      f'<pic:blipFill><a:blip r:embed="{r}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
      f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')

def fig(fn, cap):
    return image(fn) + para(cap,'cap') + para('','blank')
PH='　【1文目に図から読み取れる結論、続けて数値】'
CROPS=[('WHT','小麦'),('RIC','米'),('CGR','粗粒穀物'),('OSD','油糧種子'),('SGC','甘味資源作物'),
       ('VFN','イモ類・豆類・ナッツ類・野菜・果物'),('OCR','その他の作物（嗜好作物・香辛料）')]
body = heading('4.1.1 世界全体の農業経済指標の推移',2) + ''.join(SEC['4.1.1']) + \
  fig('fig4-1_ts_world.png','図4.1　世界全体の外生収量、生産者価格、収穫面積、生産量、消費量の推移（作物13品目の合計、2015〜2050年）')
body += heading('4.1.2 作物別・地域別の気候変動影響',2) + ''.join(SEC['4.1.2'])
for k,(c,j) in enumerate(CROPS):
    n=k+2
    if k==0:
        cap=f'図4.{n}　2050年における{j}の気候変動影響（上：流域別の外生収量の変化率、下：AgMIP 13地域別の生産者価格、収穫面積、生産量、消費量、純輸入量の変化率）'
    else:
        cap=f'図4.{n}　2050年における{j}の気候変動影響（図の構成は図4.2と同じ）' if c!='SGC' else f'図4.{n}　2050年における{j}の気候変動影響（図の構成は図4.2と同じ。純輸入量は示さない）'
    body += fig(f'fig4-2_crop_{c}.png', cap)
body += heading('4.1.3 外生収量の変化に対する各指標の応答',2) + ''.join(SEC['4.1.3']) + \
  fig('fig4-9_scatter_yexo.png','図4.9　2050年における外生収量の変化率に対する各指標の変化率（国×流域×品目）')
body += heading('4.1.4 生産量の変化の要因分解',2) + ''.join(SEC['4.1.4']) + \
  fig('fig4-10_decomp_reg13.png','図4.10　2050年における生産量の変化の要因分解（小麦、米、粗粒穀物、油糧種子の重量の合計）')
body += heading('4.1.5 カロリー摂取量の変化',2) + ''.join(SEC['4.1.5']) + \
  fig('fig4-11_kcal_world.png','図4.11　世界全体の作物由来のカロリー摂取量の推移（棒：RCP7.0の作物区分別、点：Baselineの合計）') + \
  fig('fig4-12_kcal_cty_map.png','図4.12　2050年における国別の一人当たりカロリー摂取量（作物由来）の変化率')
body += heading('4.1.6 地表オゾン濃度の変化の考慮による違い',2) + ''.join(SEC['4.1.6']) + \
  fig('fig4-13_ozone_yexo_map.png','図4.13　地表オゾン濃度の変化の考慮による外生収量の変化率の差（2050年、生産ユニット別）') + \
  fig('fig4-14_ozone_price_reg13.png','図4.14　地表オゾン濃度の変化の考慮による生産者価格の変化率の差（2050年、AgMIP 13地域）') + \
  fig('fig4-15_ozone_kcal_reg13.png','図4.15　地表オゾン濃度の変化の考慮による一人当たりカロリー摂取量（作物由来）の変化率の差（2050年、AgMIP 13地域）')

t0=x.find('<w:sectPr',x.find('TOC \\o'))
i=x.find('4.1.1 （指標名）',t0); s=x.rfind('<w:p ',0,i)
j=x.find('4.2 考察</w:t>',t0); e=x.rfind('<w:p ',0,j)
x = x[:s] + body + x[e:]
k=x.find('【この章で報告する内容】',t0); ps=x.rfind('<w:p ',0,k); pe=x.find('</w:p>',k)+6
x = x[:ps] + ''.join(SEC['intro']) + x[pe:]
open(f'{U}/word/_rels/document.xml.rels','w',encoding='utf8').write(rels)
ct=open(f'{U}/[Content_Types].xml',encoding='utf8').read()
if 'Extension="png"' not in ct:
    ct=ct.replace('<Default ','<Default Extension="png" ContentType="image/png"/><Default ',1)
    open(f'{U}/[Content_Types].xml','w',encoding='utf8').write(ct)

# ---------- 2. 節区切り：第1章から本文の番号を 1 から始め、2.2 の前の区切りでは振り直さない
secs=[m.start() for m in re.finditer('<w:sectPr',x)]
def edit_sect(k, f):
    global x
    s=[m.start() for m in re.finditer('<w:sectPr',x)][k]; e=x.find('</w:sectPr>',s)+11
    x=x[:s]+f(x[s:e])+x[e:]
edit_sect(2, lambda t: t.replace('<w:type w:val="continuous"/>',''))          # 第1章の頁から新しい頁で始める
edit_sect(3, lambda t: t.replace('<w:pgNumType w:start="1"/>',''))             # 2.2 以降は番号を続ける
open(f'{U}/word/document.xml','w',encoding='utf8').write(x)
print('done')
