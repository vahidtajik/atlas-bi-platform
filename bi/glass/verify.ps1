$ErrorActionPreference='Stop'
Add-Type -Path 'C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
$c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=.\SQL2022;Initial Catalog=AtlasGlassPreview')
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
$rows=Read-Atlas 'EVALUATE SUMMARIZECOLUMNS(Picker[KeyMonth],"Sales",[Now Revenue],"Profit",[Now Earnings],"Margin",[Now Rate],"Count",[Now Bills],"Growth",[Delta Revenue],"ProfitGrowth",[Delta Earnings],"PointChange",[Delta Rate],"InvoiceGrowth",[Delta Bills],"ProfitDiff",[Diff Earnings],"Plot",SUMX(VALUES(''Calendar''[MonthKey]),IF(NOT ISBLANK([Series Revenue]),1,0))) ORDER BY Picker[KeyMonth]'
$ref=Import-Csv artifacts/months.csv | Select-Object -Last 7
if ($rows.Rows.Count -ne 6) {throw 'Expected six months'}
for($i=0;$i -lt 6;$i++){
 $r=$rows.Rows[$i]
 $old=$ref[$i]
 $new=$ref[$i+1]
 $m=[double]$new.Profit/[double]$new.Sales
 $expected=@([double]$new.Sales,[double]$new.Profit,$m,[double]$new.Invoices,([double]$new.Sales/[double]$old.Sales-1),([double]$new.Profit/[double]$old.Profit-1),(100*($m-[double]$old.Profit/[double]$old.Sales)),([double]$new.Invoices/[double]$old.Invoices-1),([double]$new.Profit-[double]$old.Profit),6)
 if($r[0] -ne $new.MonthKey){throw 'Order'}
 for($j=0;$j -lt $expected.Count;$j++){
  if([math]::Abs([double]$r[$j+1]-$expected[$j]) -gt .000001){throw "Mismatch month $i field $j"}
 }
}
$rows.Rows[5] | Format-List
$c.Close()
'60 checks passed'
