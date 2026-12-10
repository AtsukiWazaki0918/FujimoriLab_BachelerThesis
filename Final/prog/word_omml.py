# OMML（Word の数式）を組み立てる小さな関数
F='<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'
FI='<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/><w:i/></w:rPr>'
CTRL=f'<m:ctrlPr>{F}</m:ctrlPr>'
def esc(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def r(t, plain=False):
    sty='<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ''
    return f'<m:r>{sty}{F}<m:t xml:space="preserve">{esc(t)}</m:t></m:r>'
def p(t): return r(t, True)
def sub(b, s): return f'<m:sSub><m:sSubPr>{CTRL}</m:sSubPr><m:e>{b}</m:e><m:sub>{s}</m:sub></m:sSub>'
def sup(b, s): return f'<m:sSup><m:sSupPr>{CTRL}</m:sSupPr><m:e>{b}</m:e><m:sup>{s}</m:sup></m:sSup>'
def subsup(b, s, u): return f'<m:sSubSup><m:sSubSupPr>{CTRL}</m:sSubSupPr><m:e>{b}</m:e><m:sub>{s}</m:sub><m:sup>{u}</m:sup></m:sSubSup>'
def frac(n, d): return f'<m:f><m:fPr>{CTRL}</m:fPr><m:num>{n}</m:num><m:den>{d}</m:den></m:f>'
def par(e, b='(', c=')'): return f'<m:d><m:dPr><m:begChr m:val="{b}"/><m:endChr m:val="{c}"/>{CTRL}</m:dPr><m:e>{e}</m:e></m:d>'
def nsum(lo, e): return (f'<m:nary><m:naryPr><m:chr m:val="∑"/><m:limLoc m:val="undOvr"/><m:supHide m:val="1"/>{CTRL}</m:naryPr>'
                         f'<m:sub>{lo}</m:sub><m:sup/><m:e>{e}</m:e></m:nary>')
def ln(e): return f'<m:func><m:funcPr>{CTRL}</m:funcPr><m:fName>{p("ln")}</m:fName><m:e>{par(e)}</m:e></m:func>'
def inline(e): return f'<m:oMath>{e}</m:oMath>'
def eqpara(e, num):
    return ('<w:p><w:pPr><w:pStyle w:val="11"/><w:jc w:val="center"/></w:pPr><m:oMathPara><m:oMath><m:eqArr>'
            f'<m:eqArrPr><m:maxDist m:val="1"/><m:ctrlPr>{FI}</m:ctrlPr></m:eqArrPr><m:e>{e}{r("#")}{par(r(num))}</m:e></m:eqArr></m:oMath></m:oMathPara></w:p>')
