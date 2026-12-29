$ErrorActionPreference='Stop'
$ide='C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE'
Add-Type -Path "$ide\Microsoft.AnalysisServices.Tabular.dll"
$s=New-Object Microsoft.AnalysisServices.Tabular.Server
$s.Connect('.\SQL2022')
if($s.ServerMode -ne 'Tabular'){throw 'Tabular mode required'}
$result=$s.Execute([IO.File]::ReadAllText("$pwd\bi\local\glass.json"))
$result.Messages | ForEach-Object {$_.Description}
if($result.Messages | Where-Object {$_ -is [Microsoft.AnalysisServices.XmlaError]}){throw 'Create failed'}
$s.Disconnect()
$s.Connect('.\SQL2022')
$m=$s.Databases.FindByName('AtlasGlassPreview').Model
$m.RequestRefresh('Full')
$m.SaveChanges() | Out-Null
$m.Tables | ForEach-Object {$_.Partitions | Select-Object Name,State}
$s.Disconnect()
