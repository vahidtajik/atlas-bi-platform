$ErrorActionPreference='Stop'
[void][Reflection.Assembly]::Load('Microsoft.SqlServer.ManagedDTS, Version=16.0.0.0, Culture=neutral, PublicKeyToken=89845dcd8080cc91')
$p=New-Object Microsoft.SqlServer.Dts.Runtime.Package
$p.Name='AtlasSales'
$p.ProtectionLevel='DontSaveSensitive'
$c=$p.Connections.Add('OLEDB')
$c.Name='LocalDW'
$c.ConnectionString='Provider=MSOLEDBSQL;Data Source=.\SQL2022;Initial Catalog=AtlasSalesDW;Integrated Security=SSPI;'
$t=$p.Executables.Add('STOCK:SQLTask')
$t.Name='Stage and replace invoice lines'
$t.Properties['Connection'].SetValue($t,$c.Name)
$t.Properties['SqlStatementSource'].SetValue($t,'EXEC dbo.LoadAtlas;')
$app=New-Object Microsoft.SqlServer.Dts.Runtime.Application
$app.SaveToXml("$PSScriptRoot\Atlas.dtsx",$p,$null)
