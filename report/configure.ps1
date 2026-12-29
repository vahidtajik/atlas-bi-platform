# Windows PowerShell 5.1, Administrator, for a new local SSRS Developer instance.
$ErrorActionPreference='Stop'
$server='.\SQL2022'
$catalog='AtlasReportServer'
$uri='http://localhost:8091'
function Read-AtlasSettings {
    Get-WmiObject -Namespace $ns -Class MSReportServer_ConfigurationSetting -ErrorAction Stop
}
function Confirm-AtlasResult($result) {
    if($null -eq $result -or $result.HRESULT -ne 0){throw ($result | Format-List * | Out-String)}
}
function Invoke-AtlasBatches($text){
    if(!$text){throw 'Empty configuration script'}
    $cn=New-Object System.Data.SqlClient.SqlConnection("Server=$server;Database=master;Integrated Security=true")
    $cn.Open()
    try {
        foreach($batch in ($text -split '(?im)^\s*GO\s*(?:--[^\r\n]*)?$')){
            if($batch.Trim()){
                $cmd=$cn.CreateCommand()
                $cmd.CommandTimeout=150
                $cmd.CommandText=$batch
                [void]$cmd.ExecuteNonQuery()
            }
        }
    } finally {$cn.Dispose()}
}
$ns='root\Microsoft\SqlServer\ReportServer\RS_SSRS\v16\Admin'
$cfg=Read-AtlasSettings
$cfg | Select-Object InstanceName,Version,DatabaseName,IsInitialized,WindowsServiceIdentityActual | Format-List
if($cfg.DatabaseName -and $cfg.DatabaseName -ne $catalog){throw 'Different catalog configured'}
if($cfg.WindowsServiceIdentityActual -ne 'NT SERVICE\SQLServerReportingServices'){throw 'Unexpected service identity'}
if(!$cfg.DatabaseName){
    Invoke-AtlasBatches "IF DB_ID('$catalog') IS NOT NULL OR DB_ID('$($catalog)TempDB') IS NOT NULL THROW 51120,'Catalog name already in use',1;"
    $setup=$cfg.GenerateDatabaseCreationScript($catalog,1033,$false)
    Confirm-AtlasResult $setup
    Invoke-AtlasBatches $setup.Script
    'Catalog created'
    $rights=$cfg.GenerateDatabaseRightsScript($cfg.WindowsServiceIdentityActual,$catalog,$false,$true)
    Confirm-AtlasResult $rights
    Invoke-AtlasBatches $rights.Script
    'Service catalog access configured'
    Confirm-AtlasResult ($cfg.SetDatabaseConnection($server,$catalog,2,'',''))
    'Database linked'
}
foreach($entry in @{'ReportServerWebService'='ReportServer';'ReportServerWebApp'='Reports'}.GetEnumerator()){
    $cfg=Read-AtlasSettings
    $existing=$cfg.ListReservedURLs()
    $app=$entry.Key
    $ix=[array]::IndexOf([array]$existing.Application,$app)
    if($ix -ge 0){
        if($existing.UrlString[$ix].TrimEnd('/') -ne $uri){throw 'Different URL already reserved'}
        continue
    }
    Confirm-AtlasResult ($cfg.SetVirtualDirectory($app,$entry.Value,1033))
    Confirm-AtlasResult ($cfg.ReserveURL($app,$uri,1033))
    "Reserved $uri/$($entry.Value)"
}
if(!$cfg.IsInitialized){Restart-Service SQLServerReportingServices}
for($attempt=0;$attempt -lt 12;$attempt++){
    Start-Sleep -Seconds 5
    $cfg=Read-AtlasSettings
    if($cfg.IsInitialized){break}
    $init=$cfg.InitializeReportServer($cfg.InstallationID)
    if($init.HRESULT -eq 0){break}
    if($init.HRESULT -notin @(-2147023181,-2147023174)){Confirm-AtlasResult $init}
}
$cfg=Read-AtlasSettings
$cfg | Select-Object DatabaseName,IsInitialized,IsWebServiceEnabled,IsReportManagerEnabled | Format-List
$cfg.ListReservedURLs() | Select-Object Application,UrlString | Format-List
if(!$cfg.IsInitialized){throw 'Not initialized'}
