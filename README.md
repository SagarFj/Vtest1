# Techbiz HR & Payroll — Preview 0.1.0
Made By: Vishaal Sagar

This is an initial offline desktop application, not a production-ready payroll system. Use fictional records for testing. Original supplied logos are included unchanged as WEBP files, with PNG display copies. The app icon is derived from the supplied logo; a separate HR icon was not available.

## Run on Windows 10/11
Install Python 3.12 for Windows from https://www.python.org/downloads/ (include the Python launcher). Extract this ZIP. Open Command Prompt in the extracted directory and run `build_windows.bat`. The script installs dependencies, runs tests and creates `dist\TechbizHR.exe`. If Inno Setup 6 is installed and ISCC is on PATH, it also builds `installer\TechbizHR_Setup.exe`; otherwise open installer.iss in Inno Setup and click Compile. Alternatively run `.venv\Scripts\python.exe app.py` after the dependency installation. Internet is needed for initial dependency download, not ordinary application use.

## Build through GitHub
Create a private repository, upload all files including the hidden .github folder, and open Actions → Build Windows preview → Run workflow. Download the TechbizHR-Windows artifact after a successful build. The workflow has not been executed here; Windows compilation may require adjustments.

## Quick start
1. Start the app. Add a fictional employee under Human Resources.
2. Configure working times and contribution rates under Settings.
3. Select Attendance → Weekly Timesheets. Enter the Monday date, load the week, edit exceptions and save or approve. Approved entries cannot be edited in this preview.
4. Add a cash reward and approve it; optionally create a loan and record repayments.
5. Select Payroll Management → Process Payroll. Enter employee, period, payment date and independently verified PAYE amount. Review all amounts before approving. The payroll automatically posts loan repayments and links approved cash rewards.
6. Open Payroll History; select a record and export its PDF payslip or CSV table.
7. View monthly FNPF totals under FNPF & FRCS. These are internal reports, not official submission files.
8. Use Data Management → Backup & Restore. Keep backups secure and separate from the active database.

Database: `%LOCALAPPDATA%\TechbizHR\company.sqlite3`. Do not store the active database in a synced cloud folder. The installer stores application files separately and does not intentionally delete the database on uninstall. Existing RC2 data is not compatible automatically.

## Statutory reference
FNPF announced 8% employee and 8% employer contributions effective 1 August 2026: https://myfnpf.com.fj/2026/07/15/employer-contribution-rate-change/ . The preview applies a simplified gross-pay contribution base; eligibility and earnings treatment require verification. PAYE is manually entered; see https://frcs.org.fj/our-services/taxation-section/non-individuals/employers/paye-withholding-tax/ . No statutory compliance certification is claimed.
