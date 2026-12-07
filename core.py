import sqlite3, os, datetime as dt
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
D=Decimal

def cents(v):
    return int((D(str(v))*100).quantize(D('1'), rounding=ROUND_HALF_UP))
def money(v): return f'{v/100:.2f}'
def day(v): return dt.date.fromisoformat(v)
def minutes(v):
    h,m=map(int,v.replace('.',':').split(':'))
    if not (0<=h<24 and 0<=m<60): raise ValueError('Invalid time')
    return h*60+m
def worked(start,end,break_min):
    a,b=minutes(start),minutes(end); n=(b-a)%1440-int(break_min)
    if int(break_min)<0 or n<0: raise ValueError('Invalid break')
    return n
SCHEMA='''
CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS employees(id INTEGER PRIMARY KEY,name TEXT NOT NULL,position TEXT,department TEXT,rate INTEGER NOT NULL CHECK(rate>=0),email TEXT,fnpf TEXT,tin TEXT,bank TEXT,account TEXT,start_date TEXT,annual INTEGER DEFAULT 10,sick INTEGER DEFAULT 10,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS attendance(employee INTEGER REFERENCES employees(id),date TEXT,status TEXT,start TEXT,end TEXT,break_min INTEGER,ordinary INTEGER,overtime INTEGER,rate INTEGER,approved INTEGER DEFAULT 0,PRIMARY KEY(employee,date));
CREATE TABLE IF NOT EXISTS holidays(date TEXT PRIMARY KEY,name TEXT);
CREATE TABLE IF NOT EXISTS rewards(id INTEGER PRIMARY KEY,employee INTEGER REFERENCES employees(id),date TEXT,description TEXT,amount INTEGER CHECK(amount>=0),approved INTEGER DEFAULT 0,payroll INTEGER);
CREATE TABLE IF NOT EXISTS loans(id INTEGER PRIMARY KEY,employee INTEGER REFERENCES employees(id),date TEXT,description TEXT,amount INTEGER CHECK(amount>0),installment INTEGER CHECK(installment>0),first_date TEXT);
CREATE TABLE IF NOT EXISTS repayments(id INTEGER PRIMARY KEY,loan INTEGER REFERENCES loans(id),date TEXT,amount INTEGER CHECK(amount>0),payroll INTEGER,notes TEXT);
CREATE TABLE IF NOT EXISTS payroll(id INTEGER PRIMARY KEY,employee INTEGER REFERENCES employees(id),start TEXT,end TEXT,payment_date TEXT,ordinary INTEGER,overtime INTEGER,wages INTEGER,rewards INTEGER,gross INTEGER,employee_fnpf INTEGER,employer_fnpf INTEGER,paye INTEGER,loan INTEGER,net INTEGER,status TEXT,UNIQUE(employee,start,end));
CREATE TABLE IF NOT EXISTS records(id INTEGER PRIMARY KEY,module TEXT,employee INTEGER REFERENCES employees(id),date TEXT,category TEXT,description TEXT,status TEXT);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,stamp TEXT DEFAULT CURRENT_TIMESTAMP,action TEXT,detail TEXT);
'''
class Store:
    def __init__(self,path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True)
        self.db=sqlite3.connect(self.path); self.db.row_factory=sqlite3.Row; self.db.execute('PRAGMA foreign_keys=ON'); self.db.executescript(SCHEMA)
        with self.db:
            for k,v in {'company':'Techbiz','address':'','email':'','phone':'','weekday_in':'09:30','weekday_out':'17:30','weekday_break':'30','saturday_in':'10:00','saturday_out':'14:00','overtime_multiplier':'1.5','employee_fnpf':'8','employer_fnpf':'8'}.items(): self.db.execute('INSERT OR IGNORE INTO settings VALUES (?,?)',(k,v))
    def rows(self,sql,args=()): return self.db.execute(sql,args).fetchall()
    def setting(self,k): return self.rows('SELECT value FROM settings WHERE key=?',(k,))[0][0]
    def execute(self,sql,args=(),action='Update'):
        with self.db:
            cur=self.db.execute(sql,args); self.db.execute('INSERT INTO audit(action,detail) VALUES (?,?)',(action,sql.split()[0]+' '+sql.split()[1])); return cur.lastrowid
    def balance(self,loan): return self.rows('SELECT amount-COALESCE((SELECT SUM(amount) FROM repayments WHERE loan=loans.id),0) FROM loans WHERE id=?',(loan,))[0][0]
    def repay(self,loan,date,amount,notes='Manual'):
        day(date)
        if amount<=0 or amount>self.balance(loan): raise ValueError('Repayment exceeds balance or is not positive')
        self.execute('INSERT INTO repayments(loan,date,amount,notes) VALUES (?,?,?,?)',(loan,date,amount,notes),'Loan repayment')
    def save_week(self,employee,entries,approve=False):
        rate=self.rows('SELECT rate FROM employees WHERE id=?',(employee,))[0][0]
        with self.db:
            for date,status,start,end,br,ot in entries:
                day(date)
                old=self.rows('SELECT approved FROM attendance WHERE employee=? AND date=?',(employee,date))
                if old and old[0][0]: raise ValueError('Approved attendance cannot be overwritten')
                total=worked(start,end,br) if status=='Present' else 0
                if status in ('Annual leave','Sick leave','Public holiday'): total=worked(start,end,br) if start and end else 0
                overtime=int(ot)
                if not 0<=overtime<=total: raise ValueError('Invalid overtime minutes')
                self.db.execute('INSERT OR REPLACE INTO attendance VALUES (?,?,?,?,?,?,?,?,?,?)',(employee,date,status,start,end,int(br),total-overtime,overtime,rate,int(approve)))
            self.db.execute('INSERT INTO audit(action,detail) VALUES (?,?)',('Timesheet saved',str(employee)))
    def preview(self,employee,start,end,payment,paye):
        if day(start)>day(end): raise ValueError('Invalid period')
        day(payment)
        if paye<0: raise ValueError('PAYE cannot be negative')
        if self.rows("SELECT id FROM payroll WHERE employee=? AND start<=? AND end>=? AND status='Approved'",(employee,end,start)): raise ValueError('Overlapping approved payroll')
        rows=self.rows('SELECT * FROM attendance WHERE employee=? AND date BETWEEN ? AND ? ORDER BY date',(employee,start,end))
        if len(rows)!=(day(end)-day(start)).days+1 or any(not r['approved'] for r in rows): raise ValueError('All dates require approved attendance')
        ordinary=sum(r['ordinary'] for r in rows); overtime=sum(r['overtime'] for r in rows)
        wages=int(sum((D(r['rate'])*(D(r['ordinary'])+D(r['overtime'])*D(self.setting('overtime_multiplier')))/60 for r in rows),D(0)).quantize(D('1'),rounding=ROUND_HALF_UP))
        rewards=self.rows('SELECT * FROM rewards WHERE employee=? AND date BETWEEN ? AND ? AND approved=1 AND payroll IS NULL',(employee,start,end)); bonus=sum(r['amount'] for r in rewards)
        gross=wages+bonus
        er=D(self.setting('employer_fnpf')); ee=D(self.setting('employee_fnpf'))
        if day(start)<dt.date(2026,8,1): raise ValueError('Historical FNPF rates not implemented; use periods starting 2026-08-01 or later')
        if not 0<=ee<=100 or not 0<=er<=100: raise ValueError('Invalid FNPF rates')
        ef=int((gross*ee/100).quantize(D('1'),rounding=ROUND_HALF_UP)); rf=int((gross*er/100).quantize(D('1'),rounding=ROUND_HALF_UP))
        loans=[]
        for l in self.rows('SELECT * FROM loans WHERE employee=? AND first_date<=?',(employee,end)):
            amt=min(self.balance(l['id']),l['installment'])
            if amt>0: loans.append((l['id'],amt))
        loan=sum(a for _,a in loans); net=gross-ef-paye-loan
        if net<0: raise ValueError('Deductions exceed gross pay')
        return dict(employee=employee,start=start,end=end,payment_date=payment,ordinary=ordinary,overtime=overtime,wages=wages,rewards=bonus,gross=gross,employee_fnpf=ef,employer_fnpf=rf,paye=paye,loan=loan,net=net,status='Approved'),loans,[r['id'] for r in rewards]
    def approve(self,employee,start,end,payment,paye):
        with self.db:
            p,loans,rewards=self.preview(employee,start,end,payment,paye)
            keys=list(p); cur=self.db.execute('INSERT INTO payroll('+','.join(keys)+') VALUES ('+','.join('?' for _ in keys)+')',tuple(p.values())); pid=cur.lastrowid
            for lid,amt in loans: self.db.execute('INSERT INTO repayments(loan,date,amount,payroll,notes) VALUES (?,?,?,?,?)',(lid,payment,amt,pid,'Payroll'))
            for rid in rewards: self.db.execute('UPDATE rewards SET payroll=? WHERE id=?',(pid,rid))
            self.db.execute('INSERT INTO audit(action,detail) VALUES (?,?)',('Payroll approved',str(pid)))
        return pid
    def backup(self,dest):
        if Path(dest).resolve()==self.path.resolve(): raise ValueError('Choose another file')
        db = sqlite3.connect(dest)
        try:
            self.db.backup(db)
            if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok':
                raise RuntimeError('Backup integrity check failed')
        finally:
            db.close()
