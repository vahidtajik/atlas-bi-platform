$ErrorActionPreference='Stop'
Add-Type -Path 'C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
$c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=.\SQL2022;Initial Catalog=AtlasProfit')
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
$t=Read-Atlas 'EVALUATE SUMMARIZECOLUMNS(''Calendar''[MonthKey],"Sales",[Net Sales],"Profit",[Gross Profit],"Margin",[Margin],"Invoices",[Invoices],"Mean",[Mean Invoice],"Growth",[Sales MoM],"Delta",[Profit Change],"Target",[Scenario Target],"Gap",[Gap pp]) ORDER BY ''Calendar''[MonthKey]'
$t | Select-Object -Last 2 | Format-List
$t | Export-Csv -NoTypeInformation data/raw/dax.csv
$q=Read-Atlas 'EVALUATE ROW("Client",CALCULATE([Net Sales],Customer[CustomerKey]=1,''Calendar''[MonthKey]="2016-05"),"Profit",[Gross Profit],"Sales",[Net Sales],"Loss",CALCULATE([Profit Change],Product[ProductKey]=73),"TargetProduct",CALCULATE([Scenario Target],Product[ProductKey]=73))'
$q | Format-List
$q | Export-Csv -NoTypeInformation data/raw/scope.csv
$c.Close()
