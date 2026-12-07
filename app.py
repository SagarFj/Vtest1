import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime as dt, os, sys, csv, shutil
from pathlib import Path
from core import Store,cents,money,day
from PIL import Image, ImageTk
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.utils import ImageReader
ASSETS=Path(getattr(sys,'_MEIPASS',Path(__file__).parent))/'assets'
HOME=Path(os.getenv('LOCALAPPDATA',str(Path.home()/'.local/share')))/'TechbizHR'
TODAY=lambda:dt.date.today().isoformat()
AQUA='#36d8cc'; DARK='#102c31'; BG='#f1f5f6'
class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title('Techbiz HR & Payroll — Preview 0.1'); self.geometry('1250x800'); self.minsize(920,620); self.configure(bg=BG)
        self.store=Store(HOME/'company.sqlite3'); self.expanded=None; self.images=[]
        try: self.iconbitmap(str(ASSETS/'app.ico'))
        except tk.TclError: pass
        s=ttk.Style(self); s.theme_use('clam'); s.configure('TFrame',background=BG); s.configure('TLabel',background=BG,foreground='#203a43',font=('Segoe UI',10)); s.configure('TButton',font=('Segoe UI',10),padding=7); s.configure('Treeview',rowheight=30,font=('Segoe UI',10)); s.configure('Treeview.Heading',font=('Segoe UI',10,'bold')); s.configure('Accent.TButton',background='#087e82',foreground='white'); s.map('Accent.TButton',background=[('active','#11999a')]);
        self.sidebar=tk.Frame(self,bg=DARK,width=235); self.sidebar.pack(side='left',fill='y'); self.sidebar.pack_propagate(False)
        logo=Image.open(ASSETS/'aqua.png'); logo.thumbnail((205,65)); self.logo=ImageTk.PhotoImage(logo); tk.Label(self.sidebar,image=self.logo,bg=DARK).pack(pady=(24,8)); tk.Label(self.sidebar,text='HR & PAYROLL MANAGEMENT',bg=DARK,fg='#a9c4c5',font=('Segoe UI',9)).pack(pady=(0,20));
        self.nav=tk.Frame(self.sidebar,bg=DARK); self.nav.pack(fill='both',expand=True); tk.Label(self.sidebar,text='Made By: Vishaal Sagar\nOffline • Preview 0.1',bg=DARK,fg=AQUA,justify='left',font=('Segoe UI',9)).pack(side='bottom',anchor='w',padx=15,pady=15)
        self.body=ttk.Frame(self,padding=22); self.body.pack(side='right',fill='both',expand=True)
        self.groups={'Dashboard':{'Overview':self.dashboard},'Human Resources':{'Employee Directory':self.employees,'HR Records':lambda:self.records('HR Records'),'Disciplinary Records':lambda:self.records('Disciplinary Records')},'Attendance & Rostering':{'Weekly Timesheets':self.timesheets,'Attendance History':self.attendance},'Leave Management':{'Leave Balances':self.leave,'Leave Applications':lambda:self.records('Leave Applications'),'Public Holidays':self.holidays},'Payroll Management':{'Process Payroll':self.payroll,'Payroll History':self.history,'Payslips':self.history},'FNPF & FRCS':{'Monthly FNPF':self.fnpf,'PAYE Register':self.history},'Loans & Advances':{'Active Loans':self.loans,'Individual Repayments':self.repayments},'Rewards & Performance':{'Rewards & Bonuses':self.rewards,'Performance Records':lambda:self.records('Performance Records')},'Reports & Analytics':{'Payroll Report':self.history,'Attendance Report':self.attendance,'Audit Log':self.audit},'Settings':{'Company & Payroll Settings':self.settings},'Data Management':{'Backup & Restore':self.backup},'Help & Support':{'Quick Start':self.help}}
        self.expanded='Dashboard'; self.draw_nav(); self.dashboard()
    def draw_nav(self):
        for w in self.nav.winfo_children():w.destroy()
        for g,items in self.groups.items():
            tk.Button(self.nav,text=('⌄  ' if self.expanded==g else '›  ')+g,bg='#20464b' if self.expanded==g else DARK,fg=AQUA if self.expanded==g else 'white',relief='flat',anchor='w',font=('Segoe UI',10,'bold'),padx=12,pady=7,command=lambda g=g:self.toggle(g)).pack(fill='x')
            if self.expanded==g:
                for name,fn in items.items():tk.Button(self.nav,text='     '+name,bg='#173b40',fg='white',relief='flat',anchor='w',font=('Segoe UI',10),pady=4,command=fn).pack(fill='x')
    def toggle(self,g): self.expanded=None if self.expanded==g else g; self.draw_nav()
    def page(self,title,sub=''):
        for w in self.body.winfo_children():w.destroy()
        ttk.Label(self.body,text=title,font=('Segoe UI',25,'bold')).pack(anchor='w'); ttk.Label(self.body,text=sub or 'Techbiz HR & Payroll  /  Local records').pack(anchor='w',pady=(2,18))
        self.tools=ttk.Frame(self.body); self.tools.pack(fill='x',pady=(0,12))
    def button(self,text,fn,parent=None,accent=False):
        b=ttk.Button(parent or self.tools,text=text,command=lambda:self.guard(fn),style='Accent.TButton' if accent else 'TButton'); b.pack(side='left',padx=(0,7)); return b
    def guard(self,fn):
        try:fn()
        except Exception as e:messagebox.showerror('Unable to complete action',str(e),parent=self)
    def grid(self,headers,rows,parent=None):
        f=ttk.Frame(parent or self.body); f.pack(fill='both',expand=True); t=ttk.Treeview(f,columns=list(range(len(headers))),show='headings'); sc=ttk.Scrollbar(f,orient='vertical',command=t.yview); hs=ttk.Scrollbar(f,orient='horizontal',command=t.xview); t.configure(yscrollcommand=sc.set,xscrollcommand=hs.set); sc.pack(side='right',fill='y'); hs.pack(side='bottom',fill='x'); t.pack(fill='both',expand=True)
        for i,h in enumerate(headers):t.heading(i,text=h); t.column(i,width=max(90,min(180,len(h)*9+25)),stretch=True)
        for r in rows:t.insert('', 'end',values=list(r))
        self.table=t; return t
    def selected(self):
        if not self.table.selection():raise ValueError('Select a record first')
        return self.table.item(self.table.selection()[0])['values']
    def export(self):
        path=filedialog.asksaveasfilename(defaultextension='.csv',filetypes=[('CSV','*.csv')]);
        if path:
            with open(path,'w',newline='',encoding='utf-8-sig') as f:
                w=csv.writer(f);w.writerow([self.table.heading(c)['text'] for c in self.table['columns']]); w.writerows(self.table.item(i)['values'] for i in self.table.get_children())
    def form(self,title,fields,callback):
        win=tk.Toplevel(self);win.title(title);win.transient(self);win.grab_set();f=ttk.Frame(win,padding=20);f.pack(fill='both',expand=True); vals={}
        for i,(label,default) in enumerate(fields):
            r=i//2*2;c=i%2; ttk.Label(f,text=label).grid(row=r,column=c,sticky='w',padx=8,pady=(8,2)); var=tk.StringVar(value=default[0] if isinstance(default,list) and default else str(default)); vals[label]=var
            e=ttk.Combobox(f,textvariable=var,values=default,state='readonly',width=27) if isinstance(default,list) else ttk.Entry(f,textvariable=var,width=30);e.grid(row=r+1,column=c,sticky='ew',padx=8)
        def save():
            try:callback({k:v.get() for k,v in vals.items()});win.destroy()
            except Exception as e:messagebox.showerror('Check input',str(e),parent=win)
        ttk.Button(f,text='Save',style='Accent.TButton',command=save).grid(row=(len(fields)+1)//2*2,column=0,pady=18,sticky='ew');ttk.Button(f,text='Cancel',command=win.destroy).grid(row=(len(fields)+1)//2*2,column=1,sticky='ew')
    def emps(self):return [f"{r['id']} | {r['name']}" for r in self.store.rows('SELECT id,name FROM employees WHERE active=1 ORDER BY name')]
    def empid(self,v):return int(v.split(' | ')[0])
    def dashboard(self):
        self.page('Dashboard',dt.date.today().strftime('%A, %d %B %Y')+'  •  Live local database')
        db=self.store; stats=[('Active employees',db.rows('SELECT count(*) FROM employees WHERE active=1')[0][0]),('Present today',db.rows("SELECT count(*) FROM attendance WHERE date=? AND status='Present'",(TODAY(),))[0][0]),('Approved payroll records',db.rows('SELECT count(*) FROM payroll')[0][0]),('Outstanding loans','$'+money(sum(db.balance(r[0]) for r in db.rows('SELECT id FROM loans')))),('Pending rewards',db.rows('SELECT count(*) FROM rewards WHERE approved=0')[0][0]),('Unapproved attendance days',db.rows('SELECT count(*) FROM attendance WHERE approved=0')[0][0])]
        for text,fn in [('Add employee',lambda:self.employee_form()),('Timesheets',self.timesheets),('Process payroll',self.payroll),('Backup',self.backup)]:self.button(text,fn)
        cards=ttk.Frame(self.body);cards.pack(fill='x');
        for i,(label,value) in enumerate(stats):
            c=tk.Frame(cards,bg='white',highlightthickness=1,highlightbackground='#dce7e9');c.grid(row=i//3,column=i%3,sticky='nsew',padx=5,pady=5);cards.columnconfigure(i%3,weight=1);tk.Label(c,text=label,bg='white',fg='#60777b',font=('Segoe UI',11)).pack(anchor='w',padx=15,pady=(15,0));tk.Label(c,text=value,bg='white',fg='#087e82',font=('Segoe UI',25,'bold')).pack(anchor='w',padx=15,pady=(6,15))
        ttk.Label(self.body,text='Recent payroll',font=('Segoe UI',15,'bold')).pack(anchor='w',pady=16);self.grid(['Reference','Employee','Period end','Net pay'],[(r[0],r[1],r[2],money(r[3])) for r in db.rows('SELECT p.id,e.name,p.end,p.net FROM payroll p JOIN employees e ON p.employee=e.id ORDER BY p.id DESC LIMIT 10')])
    def employees(self):
        self.page('Employee directory');self.button('Add employee',lambda:self.employee_form(),accent=True);self.button('Edit selected',lambda:self.employee_form(int(self.selected()[0])));self.button('Export CSV',self.export);self.grid(['ID','Name','Position','Department','Hourly rate','Status'],[(r['id'],r['name'],r['position'],r['department'],money(r['rate']),'Active' if r['active'] else 'Archived') for r in self.store.rows('SELECT * FROM employees ORDER BY name')])
    def employee_form(self,id=None):
        cols=['name','position','department','rate','email','fnpf','tin','bank','account','start_date','annual','sick','active']; labels=['Name','Position','Department','Hourly rate','Email','FNPF number','TIN','Bank','Account','Start date (YYYY-MM-DD)','Annual leave days','Sick leave days','Active (1/0)']; defaults=['','','','7.50','','','','','',TODAY(),10,10,1]
        if id:
            r=self.store.rows('SELECT * FROM employees WHERE id=?',(id,))[0];defaults=[money(r[c]) if c=='rate' else r[c] for c in cols]
        def save(v):
            a=[v[l] for l in labels];a[3]=cents(a[3]);day(a[9]);a[10:]=list(map(int,a[10:]));
            if not a[0].strip() or min(a[3],a[10],a[11])<0 or a[12] not in (0,1):raise ValueError('Invalid employee details')
            if id:self.store.execute('UPDATE employees SET '+','.join(c+'=?' for c in cols)+' WHERE id=?',(*a,id))
            else:self.store.execute('INSERT INTO employees('+','.join(cols)+') VALUES ('+','.join('?' for _ in a)+')',a)
            self.employees()
        self.form('Employee details',list(zip(labels,defaults)),save)
    def timesheets(self):
        self.page('Weekly timesheets','Monday to Sunday • Hours are calculated when saved'); emps=self.emps()
        if not emps:ttk.Label(self.body,text='Add an employee first.').pack();return
        emp=tk.StringVar(value=emps[0]);week=tk.StringVar(value=(dt.date.today()-dt.timedelta(days=dt.date.today().weekday())).isoformat());ttk.Combobox(self.tools,textvariable=emp,values=emps,state='readonly',width=25).pack(side='left');ttk.Entry(self.tools,textvariable=week,width=13).pack(side='left',padx=8)
        area=ttk.Frame(self.body);area.pack(fill='x');entries=[]
        def load():
            for w in area.winfo_children():w.destroy()
            entries.clear(); d=day(week.get());
            if d.weekday()!=0:raise ValueError('Select a Monday (YYYY-MM-DD)')
            for j,h in enumerate(['Date','Status','Time in','Time out','Break (min)','OT (min)']):ttk.Label(area,text=h,font=('Segoe UI',10,'bold')).grid(row=0,column=j,padx=5,pady=8)
            for i in range(7):
                date=(d+dt.timedelta(days=i)).isoformat();r=self.store.rows('SELECT * FROM attendance WHERE employee=? AND date=?',(self.empid(emp.get()),date)); holiday=self.store.rows('SELECT name FROM holidays WHERE date=?',(date,)); default=['Public holiday' if holiday else 'Present' if i<6 else 'Day off',self.store.setting('weekday_in') if i<5 else self.store.setting('saturday_in') if i==5 else '',self.store.setting('weekday_out') if i<5 else self.store.setting('saturday_out') if i==5 else '',self.store.setting('weekday_break') if i<5 else '0','0'];
                if r:default=[r[0][k] for k in ['status','start','end','break_min','overtime']]
                ttk.Label(area,text=date+(' • locked' if r and r[0]['approved'] else '')).grid(row=i+1,column=0,padx=5,pady=7,sticky='w');vs=[]
                for j,val in enumerate(default):
                    var=tk.StringVar(value=val);vs.append(var);w=ttk.Combobox(area,textvariable=var,values=['Present','Absent','Annual leave','Sick leave','Public holiday','Day off','Unpaid leave','Bereavement leave'],state='readonly',width=17) if j==0 else ttk.Entry(area,textvariable=var,width=12);w.grid(row=i+1,column=j+1,padx=4,pady=7)
                entries.append((date,vs))
        def save(approve):
            data=[(date,*(v.get() for v in vs)) for date,vs in entries];self.store.save_week(self.empid(emp.get()),data,approve);messagebox.showinfo('Saved','Timesheet saved'+(' and locked' if approve else ''));load()
        self.button('Load week',load); self.button('Save draft',lambda:save(False)); self.button('Approve & lock',lambda:save(True),accent=True);emp.trace_add('write',lambda *_:self.guard(load));load()
    def attendance(self):
        self.page('Attendance history');self.button('Export CSV',self.export);self.grid(['Employee','Date','Status','Ordinary min','Overtime min','Approved'],self.store.rows('SELECT e.name,a.date,a.status,a.ordinary,a.overtime,a.approved FROM attendance a JOIN employees e ON e.id=a.employee ORDER BY date DESC'))
    def holidays(self):
        self.page('Public holidays');self.button('Add holiday',lambda:self.form('Add holiday',[('Date (YYYY-MM-DD)',TODAY()),('Name','')],lambda v:(day(v['Date (YYYY-MM-DD)']),self.store.execute('INSERT INTO holidays VALUES (?,?)',(v['Date (YYYY-MM-DD)'],v['Name'])),self.holidays())));self.grid(['Date','Holiday'],self.store.rows('SELECT * FROM holidays ORDER BY date'))
    def leave(self):
        self.page('Leave balances','Approved attendance • calendar-year counts');year=str(dt.date.today().year);rows=[]
        for e in self.store.rows('SELECT * FROM employees'):
            a,s=[self.store.rows('SELECT count(*) FROM attendance WHERE employee=? AND approved=1 AND status=? AND date LIKE ?',(e['id'],k,year+'%'))[0][0] for k in ['Annual leave','Sick leave']];rows.append((e['name'],e['annual'],a,e['annual']-a,e['sick'],s,e['sick']-s))
        self.button('Export CSV',self.export);self.grid(['Name','Annual allocated','Taken','Remaining','Sick allocated','Taken','Remaining'],rows)
    def records(self,module):
        self.page(module,'Standalone record register — not automatically linked to payroll');
        def add(v):self.store.execute('INSERT INTO records(module,employee,date,category,description,status) VALUES (?,?,?,?,?,?)',(module,self.empid(v['Employee']),v['Date'],v['Category'],v['Description'],v['Status']));self.records(module)
        self.button('Add record',lambda:self.form(module,[('Employee',self.emps()),('Date',TODAY()),('Category',''),('Description',''),('Status',['Pending','Approved','Closed','Rejected'])],add));self.button('Export CSV',self.export);self.grid(['ID','Employee','Date','Category','Description','Status'],self.store.rows('SELECT r.id,e.name,r.date,r.category,r.description,r.status FROM records r JOIN employees e ON e.id=r.employee WHERE module=?',(module,)))
    def rewards(self):
        self.page('Rewards & bonuses');
        def add(v):day(v['Date']);self.store.execute('INSERT INTO rewards(employee,date,description,amount) VALUES (?,?,?,?)',(self.empid(v['Employee']),v['Date'],v['Description'],cents(v['Amount'])));self.rewards()
        self.button('Issue reward',lambda:self.form('Cash reward',[('Employee',self.emps()),('Date',TODAY()),('Description',''),('Amount','0')],add));self.button('Approve selected',lambda:(self.store.execute('UPDATE rewards SET approved=1 WHERE id=?',(self.selected()[0],)),self.rewards()));self.button('Export CSV',self.export);self.grid(['ID','Employee','Date','Description','Amount','Status'],[(r[0],r[1],r[2],r[3],money(r[4]),'Paid' if r[6] else 'Approved' if r[5] else 'Pending') for r in self.store.rows('SELECT r.id,e.name,r.date,r.description,r.amount,r.approved,r.payroll FROM rewards r JOIN employees e ON e.id=r.employee')])
    def loans(self):
        self.page('Loans & advances');
        def add(v):day(v['Date']);day(v['First repayment']);self.store.execute('INSERT INTO loans(employee,date,description,amount,installment,first_date) VALUES (?,?,?,?,?,?)',(self.empid(v['Employee']),v['Date'],v['Description'],cents(v['Amount']),cents(v['Per pay period']),v['First repayment']));self.loans()
        self.button('Create loan',lambda:self.form('New loan',[('Employee',self.emps()),('Date',TODAY()),('Description',''),('Amount',''),('Per pay period',''),('First repayment',TODAY())],add));self.button('Record repayment',lambda:self.form('Manual repayment',[('Date',TODAY()),('Amount',''),('Notes','')],lambda v:(self.store.repay(int(self.selected()[0]),v['Date'],cents(v['Amount']),v['Notes']),self.loans())));self.button('Export CSV',self.export);self.grid(['Loan ID','Employee','Description','Original','Per period','Balance'],[(r[0],r[1],r[2],money(r[3]),money(r[4]),money(self.store.balance(r[0]))) for r in self.store.rows('SELECT l.id,e.name,l.description,l.amount,l.installment FROM loans l JOIN employees e ON e.id=l.employee')])
    def repayments(self):
        self.page('Individual repayments');self.button('Export CSV',self.export);self.grid(['Repayment ID','Loan ID','Employee','Date','Amount','Payroll ID','Notes'],[(r[0],r[1],r[2],r[3],money(r[4]),r[5] or '',r[6]) for r in self.store.rows('SELECT r.id,r.loan,e.name,r.date,r.amount,r.payroll,r.notes FROM repayments r JOIN loans l ON l.id=r.loan JOIN employees e ON e.id=l.employee ORDER BY r.id DESC')])
    def payroll(self):
        self.page('Process payroll','Hourly employees only • PAYE manually verified • draft preview before approval');
        def preview(v):
            args=(self.empid(v['Employee']),v['Period start'],v['Period end'],v['Payment date'],cents(v['Verified PAYE amount']));p,loans,_=self.store.preview(*args);msg='\n'.join(k.replace('_',' ').title()+': $'+money(p[k]) for k in ['wages','rewards','gross','employee_fnpf','employer_fnpf','paye','loan','net']);msg+='\n\nConfirm all contribution eligibility, paid leave and deductions before approval. This is an unvalidated preview build.'
            if messagebox.askyesno('Review and approve payroll',msg,parent=self):self.store.approve(*args);self.history()
        self.button('Calculate & review',lambda:self.form('Payroll period',[('Employee',self.emps()),('Period start',(dt.date.today()-dt.timedelta(days=7)).isoformat()),('Period end',(dt.date.today()-dt.timedelta(days=1)).isoformat()),('Payment date',TODAY()),('Verified PAYE amount','')],preview),accent=True);ttk.Label(self.body,text='1. Save and approve weekly timesheets.\n2. Approve cash rewards and check loan balances.\n3. Enter the pay period and independently verified PAYE amount.\n4. Review amounts and approve.\n5. Export the payroll record or payslip.',font=('Segoe UI',12),justify='left').pack(anchor='w',pady=20)
    def history(self):
        self.page('Payroll history');self.button('Export CSV',self.export);self.button('Save payslip PDF',self.payslip,accent=True);self.grid(['ID','Employee','Start','End','Gross','Employee FNPF','Employer FNPF','PAYE','Loan','Net'],[(r[0],r[1],r[2],r[3],*(money(x) for x in r[4:])) for r in self.store.rows('SELECT p.id,e.name,p.start,p.end,p.gross,p.employee_fnpf,p.employer_fnpf,p.paye,p.loan,p.net FROM payroll p JOIN employees e ON e.id=p.employee ORDER BY p.id DESC')])
    def payslip(self):
        pid=int(self.selected()[0]);r=self.store.rows('SELECT p.*,e.name,e.position,e.department FROM payroll p JOIN employees e ON e.id=p.employee WHERE p.id=?',(pid,))[0];dest=filedialog.asksaveasfilename(defaultextension='.pdf',initialfile=f'Payslip-{pid}.pdf');
        if not dest:return
        c=canvas.Canvas(dest,pagesize=landscape(A4));w,h=landscape(A4);c.setFillColorRGB(.06,.17,.19);c.rect(25,h-105,w-50,75,fill=1,stroke=0);c.drawImage(str(ASSETS/'aqua.png'),40,h-88,width=200,height=46,mask='auto',preserveAspectRatio=True);c.setFillColorRGB(1,1,1);c.setFont('Helvetica-Bold',18);c.drawRightString(w-40,h-65,'EMPLOYEE PAYSLIP');c.setFillColorRGB(0,0,0);c.setFont('Helvetica',11);y=h-130
        for line in [self.store.setting('company')+'  '+self.store.setting('address'),f"Employee: {r['name']}    Position: {r['position']}    Department: {r['department']}",f"Period: {r['start']} to {r['end']}    Payment: {r['payment_date']}",f"Ordinary minutes: {r['ordinary']}    Overtime minutes: {r['overtime']}"]:
            c.drawString(40,y,line[:130]);y-=20
        y-=10
        for k in ['wages','rewards','gross','employee_fnpf','paye','loan','net','employer_fnpf']:
            c.setFont('Helvetica-Bold' if k in ['gross','net'] else 'Helvetica',12);c.drawString(50,y,('Rewards / Bonuses' if k=='rewards' else k.replace('_',' ').title()));c.drawRightString(w-50,y,'FJD '+money(r[k]));y-=26
        c.setFont('Helvetica',9);c.drawString(40,55,'Employer FNPF is not deducted from employee pay. Private and confidential.');c.drawString(40,40,'Preview build — independently verify payroll before use.');c.save();messagebox.showinfo('Saved',dest)
    def fnpf(self):
        self.page('Monthly FNPF report','Grouped by payroll payment month • internal report, not official submission');self.button('Export CSV',self.export);self.grid(['Month','Employee FNPF','Employer FNPF','Combined payable'],[(r[0],money(r[1]),money(r[2]),money(r[1]+r[2])) for r in self.store.rows('SELECT substr(payment_date,1,7),sum(employee_fnpf),sum(employer_fnpf) FROM payroll GROUP BY substr(payment_date,1,7) ORDER BY 1 DESC')])
    def settings(self):
        self.page('Company & payroll settings','Rates apply to future approvals only; historical rate schedules are not implemented.');fields=[(r[0],r[1]) for r in self.store.rows('SELECT * FROM settings ORDER BY key')];self.button('Edit settings',lambda:self.form('Settings',fields,lambda v:(self.store.db.executemany('UPDATE settings SET value=? WHERE key=?',[(x,k) for k,x in v.items()]),self.store.db.commit(),self.settings())));self.grid(['Setting','Value'],fields)
    def backup(self):
        self.page('Backup & restore','Local SQLite backup • keep files in a secure location');
        def create():
            dest=filedialog.asksaveasfilename(defaultextension='.sqlite3',initialfile='Techbiz-backup-'+TODAY()+'.sqlite3');
            if dest:self.store.backup(dest);messagebox.showinfo('Backup complete',dest)
        def restore():
            import sqlite3
            src=filedialog.askopenfilename(filetypes=[('SQLite database','*.sqlite3')]);
            if not src:return
            if Path(src).resolve()==self.store.path.resolve():raise ValueError('Select a different backup')
            with sqlite3.connect(src) as test:
                if test.execute('PRAGMA integrity_check').fetchone()[0]!='ok' or not test.execute("SELECT name FROM sqlite_master WHERE name='employees'").fetchone():raise ValueError('Invalid backup')
            if not messagebox.askyesno('Restore','Replace current company records? A safety backup will be created.'):return
            self.store.backup(HOME/('pre-restore-'+dt.datetime.now().strftime('%Y%m%d-%H%M%S')+'.sqlite3'));self.store.db.close();shutil.copy2(src,HOME/'company.sqlite3');self.store=Store(HOME/'company.sqlite3');self.dashboard()
        self.button('Create backup',create,accent=True);self.button('Restore backup',restore);ttk.Label(self.body,text='Database: '+str(self.store.path),wraplength=700).pack(anchor='w')
    def audit(self):self.page('Audit log','Basic action history; no authenticated user attribution');self.button('Export CSV',self.export);self.grid(['ID','Date/time','Action','Detail'],self.store.rows('SELECT * FROM audit ORDER BY id DESC'))
    def help(self):self.page('Quick start','Preview release 0.1');ttk.Label(self.body,text='Create employees → enter weekly timesheets → approve timesheets → process payroll → export payslips.\n\nThis initial build is not ready for live payroll. Read README.md and LIMITATIONS.md before use.\nDatabase and program are stored separately. Back up regularly.\n\nMade By: Vishaal Sagar',wraplength=650,justify='left').pack(anchor='w')
if __name__=='__main__':App().mainloop()
