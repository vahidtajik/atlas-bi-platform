$ErrorActionPreference='Stop'
Add-Type -Path 'C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
$c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=.\SQL2022;Initial Catalog=AtlasInsights')
$c.Open()
function Read-Atlas([string]$query){
 $cmd=$c.CreateCommand()
 $cmd.CommandText=$query
 $r=$cmd.ExecuteReader()
 $t=New-Object System.Data.DataTable
 for($i=0;$i -lt $r.FieldCount;$i++){[void]$t.Columns.Add($r.GetName($i),[object])}
 while($r.Read()){$v=New-Object object[] $r.FieldCount;[void]$r.GetValues($v);[void]$t.Rows.Add($v)}
 $r.Close()
 return ,$t
}
$t=Read-Atlas 'EVALUATE ROW("June",[June forecast],"Buyers",[Buyers],"To80",[Buyers to 80%],"Sales",[Annual sales],"AUC",[ROC AUC],"Gap",[Gap rate])'
$t | Format-List
$v=$t.Rows[0]
if([Math]::Abs($v[0]-4975593.05) -gt .005 -or $v[1] -ne 663 -or $v[2] -ne 472 -or [Math]::Abs($v[4]-0.541741) -gt .00001){throw 'Aggregate mismatch'}
foreach($pair in @(@('Comparison[Method]','Test WAPE',4),@('Cohorts[Segment]','Annual sales',5),@('Pareto[Band]','Cumulative share',10),@('Gaps[TestMonth]','Observed gap',6),@('Sales[PeriodName]','Forecast',7))){
 $q='EVALUATE SUMMARIZECOLUMNS('+ $pair[0] +',"Result",['+$pair[1]+'])'
 $t=Read-Atlas $q
 if($t.Rows.Count -ne $pair[2]){throw $q}
}
$c.Close()
'All five groups passed'
