$ErrorActionPreference = "Stop"
$root=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$pbix=Join-Path $root "powerbi\Personal_Expense_Tracker.pbix"
if(-not(Test-Path $pbix)){ throw "PBIX missing: $pbix" }
$exe=Get-ChildItem "$env:ProgramFiles\Microsoft Power BI Desktop" -Filter PBIDesktop.exe -Recurse -File | Select-Object -First 1 -ExpandProperty FullName
if(-not $exe){ throw "Power BI Desktop executable missing" }
Write-Host "Opening native PBIX $pbix"
$proc=Start-Process -FilePath $exe -ArgumentList ('"'+$pbix+'"') -PassThru
$workspace=Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop\AnalysisServicesWorkspaces'
$evidence=Join-Path $root 'reports\powerbi_live_query'
New-Item -ItemType Directory -Force -Path $evidence | Out-Null
Write-Host "Local app data:" $env:LOCALAPPDATA
Write-Host "Power BI desktop PID:" $proc.Id
$port=$null
for($attempt=0;$attempt -lt 90;$attempt++){
 Start-Sleep -Seconds 3
 $searchRoots=@(
    $workspace,
    (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces'),
    (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop')
 )
 $files=@()
 foreach($dir in $searchRoots){
  if(Test-Path $dir) {
    $files+=@(Get-ChildItem -Path $dir -Filter msmdsrv.port.txt -File -Recurse -ErrorAction SilentlyContinue)
  }
 }
 $file=$files|Sort-Object LastWriteTime -Descending|Select-Object -First 1
 if($file){
   Write-Host "Found port file" $file.FullName
   $raw=(Get-Content $file.FullName -Raw).Trim()
   if($raw -match '^[0-9]{3,5}
}
if(-not $port){
  $dirs=Get-ChildItem -Path $env:LOCALAPPDATA -Directory -ErrorAction SilentlyContinue | Where-Object {$_.Name -match 'Power|Microsoft'} | Select-Object FullName
  $dirs|Out-String|Out-File (Join-Path $evidence 'appdata_directories.txt')
  Get-Process PBIDesktop,msmdsrv -ErrorAction SilentlyContinue|Select-Object ProcessName,Id,MainWindowTitle|Out-File (Join-Path $evidence 'processes.txt')
  try {
    Add-Type -AssemblyName System.Windows.Forms; Add-Type -AssemblyName System.Drawing
    $b=[System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp=New-Object System.Drawing.Bitmap($b.Width,$b.Height)
    $g=[System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($b.Location,[System.Drawing.Point]::Empty,$b.Size)
    $bmp.Save((Join-Path $evidence 'desktop_at_failure.png'))
  } catch {Write-Warning "Screenshot unavailable: $_"}
  throw "Power BI Analysis Services engine port did not appear"
}
Write-Host "Power BI Desktop embedded Analysis Services port acquired"
$nugetCmd=Get-Command nuget.exe -ErrorAction SilentlyContinue
if(-not $nugetCmd){throw "NuGet CLI not found on runner"}
$packages=Join-Path $env:TEMP 'analysis_client_packages'
nuget install Microsoft.AnalysisServices.AdomdClient.retail.amd64 -OutputDirectory $packages -ExcludeVersion -NonInteractive -Verbosity quiet | Out-Null
$dll=Join-Path $packages 'Microsoft.AnalysisServices.AdomdClient.retail.amd64\lib\net45\Microsoft.AnalysisServices.AdomdClient.dll'
if(-not(Test-Path $dll)){throw "Microsoft ADOMD.NET DLL missing: $dll"}
Add-Type -Path $dll
$conn=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$conn.ConnectionString="Data Source=localhost:$port"
$conn.Open()
try{
  $cmd=$conn.CreateCommand()
  $cmd.CommandTimeout=180
  $cmd.CommandText='EVALUATE ROW("Gross",[Gross Expenses],"Refunds",[Total Refunds],"Net",[Net Expenses],"Budget",[Total Budget],"Count",[Transaction Count])'
  $reader=$cmd.ExecuteReader()
  if(-not $reader.Read()){throw "Power BI returned no KPI rows"}
  $metrics=@{}
  for($i=0;$i -lt $reader.FieldCount;$i++) {$metrics[$reader.GetName($i)]=[decimal]$reader.GetValue($i)}
  $reader.Close()
  $net=($metrics.Keys | Where-Object {$_ -match 'Net'}) | Select-Object -First 1
  $gross=($metrics.Keys | Where-Object {$_ -match 'Gross'}) | Select-Object -First 1
  $budget=($metrics.Keys | Where-Object {$_ -match 'Budget'}) | Select-Object -First 1
  Write-Host ('Power BI imported model KPIs: '+($metrics|ConvertTo-Json -Compress))
  if([math]::Abs([double]($metrics[$net]-[decimal]411248.34)) -gt .01){throw "Power BI net KPI does not match Python/Oracle source"}
  if([math]::Abs([double]($metrics[$gross]-[decimal]437139.49)) -gt .01){throw "Power BI gross KPI does not match Python/Oracle source"}
  if([math]::Abs([double]($metrics[$budget]-[decimal]300000)) -gt .01){throw "Power BI total budget mismatch"}
  $query=(Get-Content (Join-Path $root 'powerbi\Monthly_Reconciliation_DAX.dax') -Raw)
  $cmd.CommandText=$query
  $reader=$cmd.ExecuteReader()
  $rows=New-Object System.Collections.Generic.List[Object]
  while($reader.Read()){
     $month=[string]$reader.GetValue(0)
     $amount=[decimal]$reader.GetValue(1)
     $rows.Add([pscustomobject]@{month_start=$month;net=[math]::Round($amount,2)})
  }
  $reader.Close()
  if($rows.Count -ne 12){throw "Expected 12 Power BI monthly rows but found $($rows.Count)"}
  $out=Join-Path $root "reports\powerbi_monthly.csv"
  $rows|Export-Csv -Path $out -NoTypeInformation -Encoding UTF8
  Write-Host "Wrote independent live DAX Power BI monthly export: $out"
  Write-Host ($rows|Format-Table|Out-String)
  $metrics|ConvertTo-Json |Set-Content (Join-Path $root 'reports\powerbi_live_kpis.json')
}finally{
 $conn.Close()
}
) {$port=[int]$raw;break}
 }
 if(($attempt % 15) -eq 0){
    Write-Host "Port probe attempt" $attempt
    Get-Process PBIDesktop,msmdsrv -ErrorAction SilentlyContinue | Select-Object ProcessName,Id,MainWindowTitle | Format-Table | Out-String | Write-Host
 }
 if($proc.HasExited) {Write-Warning "Desktop process exited while waiting for its embedded AS service"}
}
if(-not $port){throw "Power BI Analysis Services engine port did not appear"}
Write-Host "Power BI Desktop embedded Analysis Services port acquired"
$nugetCmd=Get-Command nuget.exe -ErrorAction SilentlyContinue
if(-not $nugetCmd){throw "NuGet CLI not found on runner"}
$packages=Join-Path $env:TEMP 'analysis_client_packages'
nuget install Microsoft.AnalysisServices.AdomdClient.retail.amd64 -OutputDirectory $packages -ExcludeVersion -NonInteractive -Verbosity quiet | Out-Null
$dll=Join-Path $packages 'Microsoft.AnalysisServices.AdomdClient.retail.amd64\lib\net45\Microsoft.AnalysisServices.AdomdClient.dll'
if(-not(Test-Path $dll)){throw "Microsoft ADOMD.NET DLL missing: $dll"}
Add-Type -Path $dll
$conn=New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$conn.ConnectionString="Data Source=localhost:$port"
$conn.Open()
try{
  $cmd=$conn.CreateCommand()
  $cmd.CommandTimeout=180
  $cmd.CommandText='EVALUATE ROW("Gross",[Gross Expenses],"Refunds",[Total Refunds],"Net",[Net Expenses],"Budget",[Total Budget],"Count",[Transaction Count])'
  $reader=$cmd.ExecuteReader()
  if(-not $reader.Read()){throw "Power BI returned no KPI rows"}
  $metrics=@{}
  for($i=0;$i -lt $reader.FieldCount;$i++) {$metrics[$reader.GetName($i)]=[decimal]$reader.GetValue($i)}
  $reader.Close()
  $net=($metrics.Keys | Where-Object {$_ -match 'Net'}) | Select-Object -First 1
  $gross=($metrics.Keys | Where-Object {$_ -match 'Gross'}) | Select-Object -First 1
  $budget=($metrics.Keys | Where-Object {$_ -match 'Budget'}) | Select-Object -First 1
  Write-Host ('Power BI imported model KPIs: '+($metrics|ConvertTo-Json -Compress))
  if([math]::Abs([double]($metrics[$net]-[decimal]411248.34)) -gt .01){throw "Power BI net KPI does not match Python/Oracle source"}
  if([math]::Abs([double]($metrics[$gross]-[decimal]437139.49)) -gt .01){throw "Power BI gross KPI does not match Python/Oracle source"}
  if([math]::Abs([double]($metrics[$budget]-[decimal]300000)) -gt .01){throw "Power BI total budget mismatch"}
  $query=(Get-Content (Join-Path $root 'powerbi\Monthly_Reconciliation_DAX.dax') -Raw)
  $cmd.CommandText=$query
  $reader=$cmd.ExecuteReader()
  $rows=New-Object System.Collections.Generic.List[Object]
  while($reader.Read()){
     $month=[string]$reader.GetValue(0)
     $amount=[decimal]$reader.GetValue(1)
     $rows.Add([pscustomobject]@{month_start=$month;net=[math]::Round($amount,2)})
  }
  $reader.Close()
  if($rows.Count -ne 12){throw "Expected 12 Power BI monthly rows but found $($rows.Count)"}
  $out=Join-Path $root "reports\powerbi_monthly.csv"
  $rows|Export-Csv -Path $out -NoTypeInformation -Encoding UTF8
  Write-Host "Wrote independent live DAX Power BI monthly export: $out"
  Write-Host ($rows|Format-Table|Out-String)
  $metrics|ConvertTo-Json |Set-Content (Join-Path $root 'reports\powerbi_live_kpis.json')
}finally{
 $conn.Close()
}
