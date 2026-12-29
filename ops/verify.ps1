$ErrorActionPreference='Stop'
Add-Type -Path 'C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE\Microsoft.AnalysisServices.AdomdClient.dll'
$c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection('Data Source=.\SQL2022;Initial Catalog=AtlasOps')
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
$months=Read-Atlas 'EVALUATE SUMMARIZECOLUMNS(''Calendar''[MonthKey],"Sales",[Net Sales],"Profit",[Gross Profit],"Invoices",[Invoices],"Prior",[Prior year],"Plan",[Plan +5%],"Variance",[Plan variance],"Growth",[Growth YoY]) ORDER BY ''Calendar''[MonthKey]'
$baseline=Import-Csv artifacts/months.csv
if($months.Rows.Count -ne 41){throw 'Expected 41 months'}
for($i=0;$i -lt 41;$i++){
 $row=$months.Rows[$i]
 $ref=$baseline[$i]
 if($row[0] -ne $ref.MonthKey -or $row[1] -ne [decimal]$ref.Sales -or $row[2] -ne [decimal]$ref.Profit -or $row[3] -ne [int]$ref.Invoices){throw "Mismatch $i"}
 if($i -ge 12){
  $old=[decimal]$baseline[$i-12].Sales
  if($row[4] -ne $old -or [math]::Abs($row[5]-1.05*$old) -gt .005 -or [math]::Abs($row[6]-($row[1]-1.05*$old)) -gt .005 -or [math]::Abs($row[7]-($row[1]/$old-1)) -gt .000001){throw "Scenario mismatch $i"}
 }
}
$t=Read-Atlas 'EVALUATE ROW("OK",[On time],"Late",[Late],"Unknown",[Unknown],"Rate",[On time rate],"Risk",[At risk],"Refill",[Refill units],"Customers",[Buyers],"Units",[Units],"Growth",[Growth YoY])'
$t | Format-List
$v=$t.Rows[0]
if($v[0] -ne 65956 -or $v[1] -ne 4470 -or $v[2] -ne 84 -or $v[4] -ne 2 -or [math]::Abs($v[3]-65956/70426) -gt .000001){throw 'Operations mismatch'}
foreach($dim in 'Customer[CategoryName]','Product[SupplierName]','Sales[SellerName]','Customer[StateName]','Customer[TerritoryName]'){
 $groups=Read-Atlas "EVALUATE SUMMARIZECOLUMNS($dim,`"Sales`",[Net Sales],`"Profit`",[Gross Profit],`"Buyers`",[Buyers],`"Avg`",[Sales per buyer],`"Unit`",[Profit per unit])"
 $sum=[decimal]0
 foreach($r in $groups.Rows){$sum+=$r[1]}
 if($sum -ne 172261341.20){throw "Group mismatch $dim"}
}
$c.Close()
'41 months, 29 comparisons and 5 breakdowns passed'
