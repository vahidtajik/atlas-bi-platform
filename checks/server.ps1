# Windows PowerShell, under the intended report viewer's regular identity.
$ErrorActionPreference='Stop'
$root='http://localhost:8091'
$http=New-Object Net.WebClient
$http.UseDefaultCredentials=$true
$http.Proxy=$null
try {
    $portal=$http.DownloadString("$root/Reports/")
    if($portal -notmatch 'html'){throw 'Unexpected portal response'}
    "Portal responded ($($portal.Length) chars)"
    $item=$http.DownloadString("$root/Reports/api/v2.0/Reports(Path='/Atlas/Customers')") | ConvertFrom-Json
    if($item.Path -ne '/Atlas/Customers'){throw 'Cannot resolve report in portal'}
    "Portal report $($item.Path)"
    foreach($customer in 0,1){
        $url="$root/ReportServer?/Atlas/Customers&rs:Command=Render&rs:Format=PDF&Start=2016-05-01&Stop=2016-06-01&Customer=$customer"
        $data=$http.DownloadData($url)
        if([Text.Encoding]::ASCII.GetString($data,0,5) -ne '%PDF-'){throw 'Invalid PDF response'}
        [IO.File]::WriteAllBytes("$pwd\data\raw\server-$customer.pdf",$data)
        "Customer $customer rendered ($($data.Length) bytes)"
    }
} finally {$http.Dispose()}
$sql=@"
SET NOCOUNT ON;
SELECT b.Customer,COUNT(DISTINCT CASE WHEN IsCreditNote=0 THEN InvoiceID END) Invoices,
       SUM(NetSales) Sales,SUM(GrossProfit) Profit
FROM dbo.FactInvoiceLine f CROSS JOIN (VALUES(0),(1)) b(Customer)
WHERE DateKey>='20160501' AND DateKey<'20160601'
AND (b.Customer=0 OR f.CustomerKey=b.Customer)
GROUP BY b.Customer ORDER BY b.Customer;
"@
$totals=sqlcmd -S .\SQL2022 -E -b -W -s ',' -h -1 -d AtlasSalesDW -Q $sql
if($LASTEXITCODE){throw 'SQL control failed'}
@('Customer,Invoices,Sales,Profit')+$totals | Set-Content -Encoding UTF8 data/raw/server-control.csv
