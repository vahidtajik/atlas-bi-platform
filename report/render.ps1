param([string]$Start='2016-05-01',[string]$Stop='2016-06-01',[int]$Customer=0)
$ErrorActionPreference='Stop'
$ide='C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE'
$work="$pwd\data\raw"
Copy-Item "$ide\Microsoft.ReportViewer.*.dll" $work
Copy-Item "$work\types\lib\net40\Microsoft.SqlServer.Types.dll" $work
& "$env:windir\Microsoft.NET\Framework64\v4.0.30319\csc.exe" /nologo /out:data\raw\Render.exe /r:data\raw\Microsoft.ReportViewer.Common.dll /r:data\raw\Microsoft.ReportViewer.WinForms.dll report\Render.cs
if($LASTEXITCODE){throw 'Compilation failed'}
& "$work\Render.exe" $Start $Stop $Customer
if($LASTEXITCODE){throw 'Report failed'}
