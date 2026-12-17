"""Acquire public bibliographic fields, with a local file cache."""
import json,sys,time,urllib.request as ur
from pathlib import Path
ISSNS={'1939-0122':'Security and Communication Networks','1530-8669':'Wireless Communications and Mobile Computing','1687-7268':'Journal of Sensors','1875-905X':'Mobile Information Systems','2314-4629':'Journal of Mathematics','2314-8888':'Journal of Function Spaces','2050-7038':'International Transactions on Electrical Energy Systems'}
URL='https://api.crossref.org/journals/{}/works?filter=from-pub-date:2022-01-01,until-pub-date:2022-12-31,type:journal-article&rows=1000&select=DOI,title,container-title,update-to&sort=published&order=asc'
WATCH='https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv?ref_type=heads&inline=false'
def download(root):
    root.mkdir(exist_ok=True)
    for name,url in [('watch.csv',WATCH)]+[(i+'.json',URL.format(i)) for i in ISSNS]:
        f=root/name
        if f.exists():continue
        time.sleep(1.3)
        try:
            with ur.urlopen(ur.Request(url,headers={'User-Agent':'TitleCue/1.0 (metadata research)'}),timeout=40)as resp:b=resp.read()
            if name.endswith('.json'):print(name,len(json.loads(b)['message']['items']))
            f.write_bytes(b)
        except Exception as e:print(name,str(e)[:130])
if __name__=='__main__':download(Path(sys.argv[1]))

