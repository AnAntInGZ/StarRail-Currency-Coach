#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif

[Setup]
AppId={{46B2D586-0729-4BD7-B659-D84DF6BE1898}
AppName=StarRail Currency Coach
AppVersion={#AppVersion}
AppPublisher=AnAntInGZ
AppPublisherURL=https://github.com/AnAntInGZ/StarRail-Currency-Coach
DefaultDirName={localappdata}\Programs\StarRail-Currency-Coach
DefaultGroupName=StarRail Currency Coach
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0.19041
OutputDir=..\dist\release
OutputBaseFilename=StarRail-Currency-Coach-{#AppVersion}-Windows-x64-Setup
UninstallDisplayIcon={app}\StarRail-Currency-Coach.exe
LicenseFile=..\LICENSE
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\StarRail-Currency-Coach\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\StarRail Currency Coach"; Filename: "{app}\StarRail-Currency-Coach.exe"
Name: "{autodesktop}\StarRail Currency Coach"; Filename: "{app}\StarRail-Currency-Coach.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\StarRail-Currency-Coach.exe"; Description: "{cm:LaunchProgram,StarRail Currency Coach}"; Flags: nowait postinstall skipifsilent
