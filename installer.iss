[Setup]
AppId=TechbizHRPreview
AppName=Techbiz HR and Payroll Preview
AppVersion=0.1.0
AppPublisher=Techbiz
DefaultDirName={localappdata}\Programs\TechbizHR
PrivilegesRequired=lowest
DefaultGroupName=Techbiz HR
OutputDir=installer
OutputBaseFilename=TechbizHR_Setup
SetupIconFile=assets\app.ico
Compression=lzma2
SolidCompression=yes
[Files]
Source: "dist\TechbizHR.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README.md"; DestDir: "{app}"
Source: "LIMITATIONS.md"; DestDir: "{app}"
[Icons]
Name: "{group}\Techbiz HR"; Filename: "{app}\TechbizHR.exe"
Name: "{userdesktop}\Techbiz HR"; Filename: "{app}\TechbizHR.exe"
[Run]
Filename: "{app}\TechbizHR.exe"; Description: "Launch Techbiz HR"; Flags: nowait postinstall skipifsilent
