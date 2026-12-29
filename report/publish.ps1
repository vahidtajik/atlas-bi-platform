# Windows PowerShell 5.1, elevated only for initial SSRS setup.
$ErrorActionPreference='Stop'
$ns='root\Microsoft\SqlServer\ReportServer\RS_SSRS\v16\Admin'
$cfg=Get-WmiObject -Namespace $ns -Class MSReportServer_ConfigurationSetting
if($cfg.DatabaseName -ne 'AtlasReportServer'){throw 'Check catalog'}
$cfg.ListReservedURLs() | Select-Object Application,UrlString | Format-List
if(!$cfg.IsInitialized){
    $init=$cfg.InitializeReportServer($cfg.InstallationID)
    if($init.HRESULT -ne 0){throw "Initialization failed $($init.HRESULT) $($init.ExtendedErrors)"}
}
$cfg=Get-WmiObject -Namespace $ns -Class MSReportServer_ConfigurationSetting
$cfg | Select-Object DatabaseName,IsInitialized,IsWebServiceEnabled,IsReportManagerEnabled | Format-List
if(!$cfg.IsInitialized){throw 'Not initialized'}
$api='http://localhost:8091/ReportServer/ReportService2010.asmx?wsdl'
$rs=New-WebServiceProxy -Uri $api -UseDefaultCredential -Namespace AtlasRS
$rs.Timeout=120000
if(!($rs.ListChildren('/', $false) | Where-Object Path -eq '/Atlas')){
    [void]$rs.CreateFolder('Atlas','/',$null)
}
$warnings=$null
$source=[IO.File]::ReadAllBytes("$pwd\report\Customers.rdl")
if($rs.ListChildren('/Atlas',$false) | Where-Object Path -eq '/Atlas/Customers'){
    'Existing report retained'
}else{
    $item=$rs.CreateCatalogItem('Report','Customers','/Atlas',$false,$source,$null,[ref]$warnings)
    $item.Path
    $warnings | ForEach-Object {$_.Message}
}
# Direct read access to the project folder for the deploying Windows user only.
$inherited=$false
$rules=@($rs.GetPolicies('/Atlas',[ref]$inherited))
$me=[Security.Principal.WindowsIdentity]::GetCurrent().Name
if(!($rules | Where-Object GroupUserName -eq $me)){
    $rule=New-Object AtlasRS.Policy
    $role=New-Object AtlasRS.Role
    $role.Name='Browser'
    $rule.GroupUserName=$me
    $rule.Roles=@($role)
    $rs.SetPolicies('/Atlas',($rules+@($rule)))
}
$rs.ListChildren('/Atlas',$false) | Select-Object Path,TypeName | Format-Table
