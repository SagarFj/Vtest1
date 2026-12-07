import unittest,tempfile
from pathlib import Path
from core import Store,worked,cents
class CoreTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.s=Store(Path(self.tmp.name)/'db.sqlite3');self.e=self.s.execute('INSERT INTO employees(name,rate) VALUES (?,?)',('Test',650))
 def tearDown(self):self.s.db.close();self.tmp.cleanup()
 def test_minutes(self):self.assertEqual(worked('09:30','17:45',30),465);self.assertEqual(cents('6.505'),651)
 def test_payroll(self):
  self.s.save_week(self.e,[('2026-12-07','Present','09:30','17:30','30','0')],True)
  l=self.s.execute('INSERT INTO loans(employee,date,description,amount,installment,first_date) VALUES (?,?,?,?,?,?)',(self.e,'2026-12-01','Phone',1000,500,'2026-12-01'))
  p,_,_=self.s.preview(self.e,'2026-12-07','2026-12-07','2026-12-08',0);self.assertEqual(p['wages'],4875);self.assertEqual(p['employee_fnpf'],390);self.assertEqual(p['net'],3985);self.assertEqual(self.s.balance(l),1000)
  self.s.approve(self.e,'2026-12-07','2026-12-07','2026-12-08',0);self.assertEqual(self.s.balance(l),500)
  with self.assertRaises(ValueError):self.s.approve(self.e,'2026-12-07','2026-12-07','2026-12-08',0)
  with self.assertRaises(ValueError):self.s.repay(l,'2026-12-08',501)
 def test_backup(self):
  dest=Path(self.tmp.name)/'backup.sqlite3'
  self.s.backup(dest)
  dest.unlink()
  self.assertFalse(dest.exists())
 def test_locked(self):
  a=[('2026-12-07','Present','09:30','17:30','30','0')];self.s.save_week(self.e,a,True)
  with self.assertRaises(ValueError):self.s.save_week(self.e,a,False)
if __name__=='__main__':unittest.main()
