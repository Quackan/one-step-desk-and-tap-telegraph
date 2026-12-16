"""Summarize the replay without reproducing any article content."""
from folio import ROOT, read
from html import escape


def make_chart():
    chart = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="575" viewBox="0 0 1160 575" role="img" aria-labelledby="title desc">',
             '<title id="title">Comparing 57 published page pairs</title>',
             '<desc id="desc">Nine targeted figures or tables have matching captions in both editions on pages that rendered differently. The page-level detector also finds layout changes elsewhere.</desc>',
             '<g font-family="Arial,sans-serif"><rect width="1160" height="575" rx="12" fill="#f6f6f1"/>']
    ink, teal, copper = "#162e36", "#14665f", "#ab431a"

    def txt(x, y, value, size=17, color=ink, bold=False):
        chart.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(value))}</text>')

    txt(34,41,"FOLIO TRACE    /    EDITION COMPARISON",16,teal,True)
    txt(34,87,"Which pages changed between editions?",34,ink,True)
    txt(34,122,"One column per PDF page. A colored number marks a caption named in a correction or revision.",19)
    for index,row in enumerate(read(ROOT/"evidence.json")):
        delta = row["delta"]
        n, m = delta["pages"]
        assert n == m
        by_page = {r["page"]:r for r in delta["changed"]}
        y = 183+index*106
        name = {"po":"PLOS","e":"eLife","a":"ACL"}[row["key"]]
        txt(34,y+21,name,21,ink,True)
        txt(34,y+45,str(n)+" pages",15)
        for number in range(1,n+1):
            x = 158+(number-1)*32
            hit = by_page.get(number,{})
            selected = number in row["located"]
            txt(x+(4 if number>9 else 8),y-6,number,14,copper if selected else ink,selected)
            chart.append(f'<rect x="{x}" y="{y}" width="27" height="39" rx="3" fill="#dce3df"/>')
            if hit.get("visual"):
                fraction = "".join(hit["tiles"]).count("1")/192
                h = max(2,round(39*fraction))
                chart.append(f'<rect x="{x}" y="{y+39-h}" width="27" height="{h}" rx="1" fill="{teal}"/>')
            if hit.get("text"):
                chart.append(f'<rect x="{x}" y="{y+44}" width="27" height="6" rx="2" fill="{ink}"/>')
            if selected:
                chart.append(f'<path d="M{x+2} {y+60}h23" stroke="{copper}" stroke-width="3"/>')
    txt(34,497,"Green height",16,teal,True)
    txt(158,497,"Share of page tiles with at least one changed pixel. This includes typography and reflow.",16)
    txt(34,524,"Dark bar",16,ink,True)
    txt(158,524,"A difference in extracted text after collapsing whitespace.",16)
    txt(34,551,"Orange line",16,copper,True)
    txt(158,551,"Changed page with a targeted caption present in both editions.",16)
    return "\n".join(chart+["</g></svg>",""])


if __name__ == "__main__":
    (ROOT/"page-map.svg").write_bytes(make_chart().encode())

