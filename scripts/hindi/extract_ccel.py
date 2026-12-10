import re,sys,html
def extract(path):
    h=open(path).read()
    a=h.index('class="book-content"'); a=h.index('>',a)+1
    b=h.index('class="popover selection-popup',a); b=h.rindex('<div',0,b)
    body=h[a:b]
    body=re.sub(r'<script.*?</script>','',body,flags=re.S)
    # block elements to markers
    out=[]
    for m in re.finditer(r'<(p|h[1-6]|blockquote|li|pre)\b([^>]*)>(.*?)</\1>',body,flags=re.S):
        tag,attr,inner=m.groups()
        cls=re.search(r'class="([^"]*)"',attr); cls=cls.group(1) if cls else ''
        inner=re.sub(r'<br\s*/?>','\n',inner)
        inner=re.sub(r'<sup[^>]*>.*?</sup>','',inner,flags=re.S)
        t=html.unescape(re.sub(r'<[^>]+>','',inner)).strip()
        t=re.sub(r'[ \t]+',' ',t)
        if not t: continue
        out.append((tag,cls,t))
    return out
if __name__=='__main__':
    for tag,cls,t in extract(sys.argv[1]): print(f'[{tag}.{cls}] {t[:110]}')
