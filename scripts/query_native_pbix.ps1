$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest

$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$pbix = Join-Path $root 'powerbi\Personal_Expense_Tracker.pbix'
$evidence = Join-Path $root 'reports\powerbi_live_query'
New-Item -ItemType Directory -Force -Path $evidence | Out-Null

if (-not (Test-Path $pbix)) { throw "PBIX missing: $pbix" }
$programFiles = @($env:ProgramFiles, [Environment]::GetEnvironmentVariable('ProgramFiles(x86)')) | Where-Object {$_}
$exe = $null
foreach($dir in $programFiles) {
  $candidate = Join-Path $dir 'Microsoft Power BI Desktop\bin\PBIDesktop.exe'
  if(Test-Path $candidate) { $exe=$candidate; break }
  $matches = @(Get-ChildItem -Path $dir -Filter 'PBIDesktop.exe' -File -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1)
  if($matches.Count -gt 0) { $exe=$matches[0].FullName; break }
}
if (-not $exe) { throw 'Power BI Desktop executable missing after installation' }

Write-Host "Launching Power BI Desktop with $pbix"
$proc = Start-Process -FilePath $exe -ArgumentList ('"'+$pbix+'"') -PassThru
$searchRoots = @(
  (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop\AnalysisServicesWorkspaces'),
  (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop Store App\AnalysisServicesWorkspaces'),
  (Join-Path $env:LOCALAPPDATA 'Microsoft\Power BI Desktop')
)
$port = $null
for($attempt=0; $attempt -lt 100; $attempt++){
  Start-Sleep -Seconds 3
  $files = @()
  foreach($folder in $searchRoots) {
    if(Test-Path $folder){
      $files += @(Get-ChildItem -Path $folder -Filter 'msmdsrv.port.txt' -File -Recurse -ErrorAction SilentlyContinue)
    }
  }
  $latest = $files | Sort-Object LastWriteTime -Descending | Select-Object -First 1
  if($null -ne $latest) {
    $raw = (Get-Content -LiteralPath $latest.FullName -Raw).Trim()
    if($raw -match '^[0-9]{3,5}$') {
      $port = [int]$raw
      Write-Host "Power BI embedded Analysis Services port: $port"
      break
    }
  }
  if(($attempt % 10) -eq 0) { Write-Host "Waiting for Power BI model / port: attempt $attempt" }
}
if(-not $port) {
  Write-Host 'Port file not found. Inspecting the actual Power BI Analysis Services listening sockets.'
  $servers = @(Get-CimInstance Win32_Process -Filter "Name = 'msmdsrv.exe'" -ErrorAction SilentlyContinue)
  $servers | Select-Object ProcessId,ParentProcessId,CommandLine | Format-List | Out-File (Join-Path $evidence 'ssas_commandlines.txt')
  foreach($server in $servers) {
    $listeners = @(Get-NetTCPConnection -OwningProcess $server.ProcessId -State Listen -ErrorAction SilentlyContinue)
    $listeners | Select-Object LocalAddress,LocalPort,OwningProcess,State | Export-Csv -Path (Join-Path $evidence "listeners_$($server.ProcessId).csv") -NoTypeInformation
    foreach($listener in $listeners) {
      if($listener.LocalPort -ge 1024) {
        $candidate=[int]$listener.LocalPort
        Write-Host "Detected Analysis Services listening TCP port $candidate (PID $($server.ProcessId))"
        $port=$candidate
        break
      }
    }
    if($port) { break }
  }
}
if(-not $port) {
  Get-Process PBIDesktop,msmdsrv -ErrorAction SilentlyContinue | Select-Object ProcessName,Id,MainWindowTitle | Out-File (Join-Path $evidence 'processes.txt')
  throw 'Power BI embedded Analysis Services TCP port was not found. See process diagnostics.'
}

# Resolve ADOMD.NET directly from the NuGet package; never install dependencies in the repository.
$packages = Join-Path $env:TEMP 'finance_adomd_packages'
New-Item -ItemType Directory -Force -Path $packages | Out-Null
if (-not (Get-Command nuget.exe -ErrorAction SilentlyContinue)) {
  throw 'nuget.exe is missing from the Windows runner'
}
nuget install Microsoft.AnalysisServices.AdomdClient.retail.amd64 -OutputDirectory $packages -ExcludeVersion -NonInteractive -Verbosity quiet | Out-Null
$dll = Join-Path $packages 'Microsoft.AnalysisServices.AdomdClient.retail.amd64\lib\net45\Microsoft.AnalysisServices.AdomdClient.dll'
if(-not(Test-Path $dll)) {throw "Microsoft ADOMD.NET library missing: $dll"}
Add-Type -Path $dll

$conn = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection
$conn.ConnectionString = "Data Source=localhost:$port"
$conn.Open()
try {
  $cmd = $conn.CreateCommand()
  $cmd.CommandTimeout = 180
  $cmd.CommandText = 'EVALUATE ROW("Gross",[Gross Expenses],"Refunds",[Total Refunds],"Net",[Net Expenses],"Budget",[Total Budget],"Count",[Transaction Count])'
  $reader = $cmd.ExecuteReader()
  if(-not $reader.Read()) {throw 'Power BI returned no KPI rows'}
  $metrics = @{}
  for($i=0; $i -lt $reader.FieldCount; $i++) {
    $metrics[$reader.GetName($i)] = [decimal]$reader.GetValue($i)
  }
  $reader.Close()

  Write-Host ('Live Power BI KPIs: ' + ($metrics | ConvertTo-Json -Compress))
  $gross = @($metrics.Keys | Where-Object {$_ -match 'Gross'})[0]
  $net = @($metrics.Keys | Where-Object {$_ -match 'Net'})[0]
  $budget = @($metrics.Keys | Where-Object {$_ -match 'Budget'})[0]
  if([math]::Abs([double]($metrics[$net] - [decimal]411248.34)) -gt 0.01) {throw 'Live Power BI net total is inconsistent with Oracle/Python'}
  if([math]::Abs([double]($metrics[$gross] - [decimal]437139.49)) -gt 0.01) {throw 'Live Power BI gross total is inconsistent with Oracle/Python'}
  if([math]::Abs([double]($metrics[$budget] - [decimal]300000.00)) -gt 0.01) {throw 'Live Power BI budget total is inconsistent with Oracle/Python'}

  $query = (Get-Content (Join-Path $root 'powerbi\Monthly_Reconciliation_DAX.dax') -Raw)
  $cmd.CommandText = $query
  $reader = $cmd.ExecuteReader()
  $rows = New-Object 'System.Collections.Generic.List[object]'
  while($reader.Read()) {
    $month = [string]$reader.GetValue(0)
    $value = [decimal]$reader.GetValue(1)
    $rows.Add([pscustomobject]@{month_start=$month;net=[math]::Round($value,2)})
  }
  $reader.Close()
  if($rows.Count -ne 12) {throw "Expected 12 live DAX months; received $($rows.Count)"}
  # Verify the newly patched sparse-month DAX time intelligence against the
  # independently exported monthly net values. This is a live AS engine query.
  $cmd.CommandText = @'
EVALUATE
SUMMARIZECOLUMNS(
    DIM_MONTH[year_month],
    "Net", [Net Expenses],
    "Prior", [Previous Month Spending],
    "Growth", [MoM Growth %]
)
ORDER BY DIM_MONTH[year_month]
'@
  $reader = $cmd.ExecuteReader()
  $timeline = New-Object 'System.Collections.Generic.List[object]'
  while($reader.Read()) {
    $name = [string]$reader.GetValue(0)
    $current = [decimal]$reader.GetValue(1)
    $prior = if($reader.IsDBNull(2)) { $null } else { [decimal]$reader.GetValue(2) }
    $growth = if($reader.IsDBNull(3)) { $null } else { [decimal]$reader.GetValue(3) }
    $timeline.Add([pscustomobject]@{month=$name;net=$current;prior=$prior;growth=$growth})
  }
  $reader.Close()
  if($timeline.Count -ne 12){throw "Time-intelligence DAX returned $($timeline.Count), not 12 months"}
  for($i=0; $i -lt 12; $i++) {
    $record = $timeline[$i]
    $expectedMonth = ([datetime]"2026-01-01").AddMonths($i).ToString("yyyy-MM")
    if($record.month -ne $expectedMonth) { throw "Unexpected DAX month: $($record.month)" }
    if([math]::Abs([double]($record.net - $rows[$i].net)) -gt 0.01) {
      throw "Live monthly DAX KPI mismatch for $expectedMonth"
    }
    if($i -eq 0) {
      if($null -ne $record.prior) { throw "January 2026 must not have a previous month in the imported model" }
    } else {
      $expectedPrior = [decimal]$rows[$i-1].net
      if($null -eq $record.prior -or [math]::Abs([double]($record.prior - $expectedPrior)) -gt 0.01) {
        throw "Previous Month Spending DAX incorrect for $expectedMonth; expected $expectedPrior"
      }
      if($expectedPrior -ne 0) {
        $expectedGrowth = ($record.net - $expectedPrior) / $expectedPrior
        if($null -eq $record.growth -or [math]::Abs([double]($record.growth - $expectedGrowth)) -gt 0.000001) {
          throw "MoM Growth DAX incorrect for $expectedMonth"
        }
      }
    }
  }
  $timeline | ConvertTo-Json | Set-Content (Join-Path $root 'reports\powerbi_live_mom.json')
  Write-Host "Live DAX previous-month and month-over-month measures PASS for all 12 months"

  $dest = Join-Path $root 'reports\powerbi_monthly.csv'
  $rows | Export-Csv -Path $dest -NoTypeInformation -Encoding UTF8
  $metrics | ConvertTo-Json | Set-Content (Join-Path $root 'reports\powerbi_live_kpis.json')
  Write-Host "Exported actual DAX monthly results: $dest"
  Write-Host ($rows | Format-Table | Out-String)
} finally {
  $conn.Close()
}
