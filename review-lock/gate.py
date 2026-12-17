"""Journal-side verification core. No SMTP and no user-supplied identity claims."""
from dataclasses import dataclass
import hashlib,json,re,secrets,sqlite3,time

def fingerprint(*values):
    return hashlib.sha256(json.dumps(values,separators=(',',':')).encode()).hexdigest()

def orcid(value):
    key=value.removeprefix('https://orcid.org/').removeprefix('http://orcid.org/')
    if not re.fullmatch(r'\d{4}-\d{4}-\d{4}-\d{3}[\dX]',key,re.ASCII):
        raise ValueError('invalid identifier')
    x=0
    for digit in key[:-1].replace('-',''):x=2*(x+int(digit))%11
    if key[-1]!='0123456789X'[(12-x)%11]:raise ValueError('invalid check digit')
    return key

@dataclass(frozen=True)
class Record:
    # From editorial records independently maintained by the journal.
    person:str
    address:str
    publication:str
    checked:int

class Gate:
    def __init__(self,path,clock=time.time):
        self.db=sqlite3.connect(path)
        self.clock=clock
        self.db.execute('CREATE TABLE IF NOT EXISTS pending (id TEXT PRIMARY KEY, proof TEXT, issued INTEGER)')

    def start(self,case,person,suggested,record,authenticated_pairs,deliver):
        now=int(self.clock())
        if not case or not record or not 0<=now-record.checked<=86400*30:return None
        if not re.fullmatch(r'[^@\s]+@[^@\s]+',suggested) or record.address!=suggested:return None
        if orcid(person)!=record.person or (record.publication,record.person) not in authenticated_pairs:return None
        ticket=secrets.token_urlsafe(24)
        code=secrets.token_urlsafe(24)
        with self.db:
            self.db.execute('DELETE FROM pending WHERE issued<=?',(now-180,))
            self.db.execute('INSERT INTO pending VALUES (?,?,?)',(ticket,fingerprint(case,ticket,record.person,code),now))
        try:deliver(record.address,ticket,code)
        except Exception:
            with self.db:self.db.execute('DELETE FROM pending WHERE id=?',(ticket,))
            raise
        return ticket

    def finish(self,case,ticket,code,oauth_subject):
        # Only call after a fresh server-verified ORCID login for this challenge.
        # The first completed callback consumes the ticket, even on mismatch.
        with self.db:
            row=self.db.execute('DELETE FROM pending WHERE id=? RETURNING proof,issued',(ticket,)).fetchone()
        if not row or not 0<=int(self.clock())-row[1]<180:return False
        try:subject=orcid(oauth_subject)
        except (ValueError,AttributeError):return False
        return secrets.compare_digest(row[0],fingerprint(case,ticket,subject,code))
