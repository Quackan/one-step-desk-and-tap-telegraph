from zipfile import ZipFile
from pathlib import Path
import hashlib,json,sys,urllib.request
from scan import screen,cv,np
URL='https://www.micc.unifi.it/downloads/MICC-F220.zip'
SHA='96d8dc06996452a36028ecf0569407d5206cfbe5f52591247380424c17c084b6'
if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else Path('MICC-F220.zip')
    if not path.exists():urllib.request.urlretrieve(URL,path)
    assert hashlib.sha256(path.read_bytes()).hexdigest()==SHA
    with ZipFile(path) as z:
        prefix='MICC-F220/'
        keys=sorted(k for k in z.namelist() if k.lower().endswith('.jpg'))
        guesses={}
        for key in keys:
            o=screen(z.read(key))
            guesses[key.split('/')[-1]]=[int(o['review']),o['independent_pairs']]
        labels={k:int(y) for k,y in map(str.split,z.read(prefix+'groundtruthDB_220.txt').decode().splitlines())}
        assert set(guesses)==set(labels) and len(labels)==220
    matrix=[[sum(labels[k]==i and guesses[k][0]==j for k in labels) for j in range(2)] for i in range(2)]
    print(matrix)
    out={'opencv':cv.__version__,'numpy':np.__version__,'source_sha256':SHA,'rows_actual_columns_predicted_clean_then_changed':matrix,'columns':['prediction','independent_pairs','reference_label'],'results':{k:guesses[k]+[labels[k]] for k in sorted(labels)}}
    Path('audit.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf8')
