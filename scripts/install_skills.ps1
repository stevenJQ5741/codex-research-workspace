[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [string]$DestinationRoot,
    [string]$PythonExe = "python",
    [switch]$UpdatePreview,
    [switch]$Rollback
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"
if ($Rollback -and $UpdatePreview) { throw "Choose either rollback or preview." }
if (-not $DestinationRoot) {
    $codexHome = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME ".codex" }
    $DestinationRoot = Join-Path $codexHome "skills"
}
$dest = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($DestinationRoot)
$helper = Join-Path $PSScriptRoot "sync_project_skills.py"
$operation = if ($Rollback) { "--rollback" } else { "--update-managed" }
if ($UpdatePreview -or $WhatIfPreference) {
    $operation = "--update-preview"
} elseif (-not $PSCmdlet.ShouldProcess($dest, "Apply verified Skill set operation $operation")) {
    return
}
& $PythonExe -X utf8 -B $helper --destination $dest $operation
if ($LASTEXITCODE -ne 0) { throw "Skill set operation failed or blocked (exit $LASTEXITCODE)." }
