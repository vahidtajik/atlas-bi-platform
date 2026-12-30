# Run overlay.py first. Only new measures are permitted.
$ErrorActionPreference='Stop'
$ide='C:\Program Files (x86)\Microsoft SQL Server Management Studio 20\Common7\IDE'
Add-Type -Path "$ide\Microsoft.AnalysisServices.Tabular.dll"
Add-Type -Path "$ide\Microsoft.AnalysisServices.AdomdClient.dll"
$s=New-Object Microsoft.AnalysisServices.Tabular.Server
$s.Connect('.\SQL2022')
$data=Get-Content bi/local/overlay.json -Raw -Encoding utf8 | ConvertFrom-Json
$times=@{}
try {
 foreach ($name in 'AtlasProfit','AtlasOps','AtlasInsights') {
    $m=$s.Databases.FindByName($name).Model
    $t=$m.Tables.Find('Sales')
    if(!$t){throw "Missing $name"}
    $times[$name]=$t.Partitions[0].RefreshedTime.ToString('yyyy-MM-dd HH:mm')
    $c=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection("Data Source=.\SQL2022;Initial Catalog=$name")
    $c.Open()
    try {
        $cmd=$c.CreateCommand()
        $defs=foreach ($r in $data.$name) {
            $old=$t.Measures.Find($r.name)
            if($old -and ($old.Expression -ne $r.expression -or $old.FormatString -ne $r.formatString)){throw "Conflict $name $($r.name)"}
            "MEASURE Sales[$($r.name)] = $($r.expression)"
        }
        $cols=foreach ($r in $data.$name) {"""$($r.name)"",[$($r.name)]"}
        $cmd.CommandText="DEFINE $($defs -join [Environment]::NewLine) EVALUATE ROW($($cols -join ','))"
        $reader=$cmd.ExecuteReader()
        if(!$reader.Read()){throw 'Empty DAX result'}
        for($i=0;$i -lt $reader.FieldCount;$i++){[void]$reader.GetValue($i)}
        $reader.Close()
    } finally {$c.Close()}
    Write-Output "$name validated $($defs.Count) expressions, Sales processed $($times[$name])"
 }
 if ($env:ATLAS_ADD_GLASS -eq 'yes'){
    foreach ($name in 'AtlasProfit','AtlasOps','AtlasInsights'){
        $m=$s.Databases.FindByName($name).Model
        $t=$m.Tables.Find('Sales')
        $added=0
        foreach ($r in $data.$name){
            if($t.Measures.Find($r.name)){continue}
            $v=New-Object Microsoft.AnalysisServices.Tabular.Measure
            $v.Name=$r.name
            $v.Expression=$r.expression
            $v.FormatString=$r.formatString
            $v.DisplayFolder=$r.displayFolder
            $t.Measures.Add($v)
            $added++
        }
        if($added){$m.SaveChanges() | Out-Null}
        Write-Output "$name added $added"
    }
 }
 $times | ConvertTo-Json | Set-Content bi/local/glass-times.json -Encoding utf8
} finally {$s.Disconnect()}
