; Copyright (c) 2026 Selim Birincioğlu. MIT License.
; OPERIX — Digital Operations Management Platform. See LICENSE.
; SPDX-License-Identifier: MIT

#ifndef MyAppVersion
  #define MyAppVersion "0.1.0"
#endif

[Setup]
AppId={{7E4A9D2C-3B81-4F6E-9A15-6C2D8E4F1B30}
AppName=OPERIX
AppVersion={#MyAppVersion}
AppVerName=OPERIX {#MyAppVersion}
AppPublisher=Selim Birincioğlu
AppPublisherURL=https://github.com/lgcnrb/operix
AppSupportURL=https://github.com/lgcnrb/operix
AppUpdatesURL=https://github.com/lgcnrb/operix/releases
AppMutex=OPERIX_Running
DefaultDirName={autopf}\OPERIX
DefaultGroupName=OPERIX
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\release
OutputBaseFilename=OPERIX-Setup-{#MyAppVersion}
SetupIconFile=..\assets\operix.ico
UninstallDisplayIcon={app}\OPERIX.exe
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
DisableProgramGroupPage=yes

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Dirs]
Name: "{app}\data"; Permissions: users-modify
Name: "{app}\data\db"; Attribs: hidden; Permissions: users-modify
Name: "{app}\data\files"; Permissions: users-modify
Name: "{app}\data\backups"; Permissions: users-modify
Name: "{app}\data\logs"; Permissions: users-modify

[Files]
Source: "..\dist\OPERIX\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\OPERIX"; Filename: "{app}\OPERIX.exe"
Name: "{group}\{cm:UninstallProgram,OPERIX}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\OPERIX"; Filename: "{app}\OPERIX.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\OPERIX.exe"; Description: "{cm:LaunchProgram,OPERIX}"; Flags: nowait postinstall skipifsilent
