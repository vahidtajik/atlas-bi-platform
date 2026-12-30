$ErrorActionPreference='Stop'
Add-Type -Path 'C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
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
$watch=[Diagnostics.Stopwatch]::StartNew()
foreach($name in 'AtlasProfit','AtlasOps','AtlasInsights'){
 $c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=.\SQL2022;Initial Catalog=$name")
 $c.Open()
 if($name -eq 'AtlasInsights'){
    $result=Read-Atlas 'EVALUATE ROW("estimate",[June forecast],"mae",[Glass winner MAE],"wape",[Glass winner WAPE],"customers",[Buyers],"count80",[Buyers to 80%])'
    $winner=Import-Csv artifacts/insights/models.csv | Sort-Object {[double]$_.validation_mae} | Select-Object -First 1
    $forecast=Import-Csv artifacts/insights/forecast.csv | Select-Object -Last 1
    $expected=@([double]$forecast.estimate,[double]$winner.test_mae,[double]$winner.test_wape,663,472)
    for($j=0;$j -lt $expected.Count;$j++){if([math]::Abs($result.Rows[0][$j]-$expected[$j]) -gt .000001){throw "Insights $j"}}
    '5 forecast and segmentation checks passed'
    $c.Close()
    continue
 }
 $totals=Read-Atlas 'EVALUATE ROW("revenue",[Net Sales],"earnings",[Gross Profit],"bills",[Invoices],"months",COUNTROWS(FILTER(SUMMARIZECOLUMNS(''Calendar''[MonthKey],"result",[Glass six Sales Focus]),NOT ISBLANK([result]))))'
 $totals.Rows[0].ItemArray
 $expected=@(172261341.20,85729180.90,70510,6)
 for($j=0;$j -lt 4;$j++){if([math]::Abs($totals.Rows[0][$j]-$expected[$j]) -gt .00001){throw "$name total $j"}}
 $rows=Read-Atlas 'EVALUATE SUMMARIZECOLUMNS(''Calendar''[MonthKey],"Sales",[Sales Focus],"Profit",[Profit Focus],"Margin",[Margin Focus],"Count",[Bills latest],"Growth",[Glass delta Sales Focus],"ProfitGrowth",[Glass delta Profit Focus],"PointChange",[Glass delta Margin Focus],"InvoiceGrowth",[Glass delta Bills latest],"ProfitDiff",[Profit Change]) ORDER BY ''Calendar''[MonthKey]'
 $ref=Import-Csv artifacts/months.csv
 if ($rows.Rows.Count -ne $ref.Count){throw 'Months'}
 for($i=1;$i -lt $ref.Count;$i++){
 $r=$rows.Rows[$i]
 $old=$ref[$i-1]
 $new=$ref[$i]
 $m=[double]$new.Profit/[double]$new.Sales
 $expected=@([double]$new.Sales,[double]$new.Profit,$m,[double]$new.Invoices,([double]$new.Sales/[double]$old.Sales-1),([double]$new.Profit/[double]$old.Profit-1),(100*($m-[double]$old.Profit/[double]$old.Sales)),([double]$new.Invoices/[double]$old.Invoices-1),([double]$new.Profit-[double]$old.Profit))
 if($r[0] -ne $new.MonthKey){throw 'Order'}
 for($j=0;$j -lt $expected.Count;$j++){
  if([math]::Abs([double]$r[$j+1]-$expected[$j]) -gt .000001){throw "Mismatch month $i field $j"}
 }
}

 $c.Close()
 "$name $($ref.Count) months, $(9*($ref.Count-1)+4) checks passed"
}
"Elapsed ms $($watch.ElapsedMilliseconds)"
