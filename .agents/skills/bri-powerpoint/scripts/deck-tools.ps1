param(
    [Parameter(Mandatory)][ValidateSet('Preflight', 'CreateTemplate', 'Inspect', 'Seed', 'CheckFit', 'Render', 'Populate', 'Polish', 'Finalize')][string]$Action,
    [string]$InputPath,
    [string]$OutputPath,
    [string]$LogoPath,
    [string]$MapPath,
    [string]$RenderDirectory,
    [string]$ChangesPath
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module (Join-Path $PSScriptRoot 'Bri.PowerPoint.psm1') -Force -DisableNameChecking
switch ($Action) {
    'Preflight' { $result = Test-BriPrerequisites }
    'CreateTemplate' { $result = New-BriTemplate -OutputPath $OutputPath -LogoPath $LogoPath }
    'Inspect' { $result = Get-BriInspection -InputPath $InputPath }
    'Seed' { $result = New-BriDeck -MapPath $MapPath -OutputPath $OutputPath -TemplatePath $InputPath }
    'CheckFit' { $result = Test-BriFit -InputPath $InputPath }
    'Render' { $result = Export-BriDeck -InputPath $InputPath -RenderDirectory $RenderDirectory }
    { $_ -in @('Populate','Polish','Finalize') } { $result = Edit-BriDeck -InputPath $InputPath -OutputPath $OutputPath -ChangesPath $ChangesPath -Operation $Action }
}
if ($OutputPath -and $Action -in @('Inspect', 'CheckFit', 'Preflight', 'Render')) {
    $destination = Assert-BriNewOutput $OutputPath
    $result | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath $destination -Encoding UTF8
}
$result | ConvertTo-Json -Depth 30
if ($Action -eq 'CheckFit' -and $result.errors.Count -gt 0) { throw 'Native CheckFit failed; see report' }
