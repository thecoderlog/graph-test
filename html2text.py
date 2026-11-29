"""Turn SEC Inline XBRL 10-K HTML into plain text (drops the hidden XBRL header)."""
import sys, re, html
from html.parser import HTMLParser
from pathlib import Path

BLOCK = {"p","div","br","tr","li","h1","h2","h3","h4","h5","h6","table","section"}
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True); s.out=[]; s.skip=0; s.stack=[]
    def handle_starttag(s, tag, attrs):
        a=dict(attrs); st=(a.get("style") or "").replace(" ","").lower()
        hidden = tag in ("script","style","ix:header") or "display:none" in st
        s.stack.append((tag,hidden))
        if hidden: s.skip+=1
        if tag in BLOCK: s.out.append("\n")
        if tag in ("td","th"): s.out.append(" | ")
    def handle_endtag(s, tag):
        for i in range(len(s.stack)-1,-1,-1):
            t,h=s.stack[i]
            if t==tag:
                for _,hh in s.stack[i:]:
                    if hh: s.skip-=1
                del s.stack[i:]; break
        if tag in BLOCK: s.out.append("\n")
    def handle_startendtag(s, tag, attrs):
        if tag=="br": s.out.append("\n")
    def handle_data(s, d):
        if not s.skip: s.out.append(d)

def convert(src, dst):
    p=P(); p.feed(Path(src).read_text(errors="ignore")); t="".join(p.out)
    t=t.replace("\xa0"," ")
    t=re.sub(r"[ \t]+"," ",t)
    t=re.sub(r"( \| )+"," | ",t)
    t=re.sub(r"\n\s*\|\s*","\n",t)
    t=re.sub(r"\n\s*\n+","\n\n",t)
    Path(dst).write_text(t.strip()+"\n")
    return len(t)

if __name__=="__main__":
    src,dst=Path(sys.argv[1]),Path(sys.argv[2]); dst.mkdir(parents=True,exist_ok=True)
    for f in sorted(src.glob("*.htm")):
        n=convert(f, dst/(f.stem+".txt")); print(f.stem, n, "chars, ~%dK tokens" % (n/4000))
