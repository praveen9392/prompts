<#
.SYNOPSIS  Install only the skills you need from this repository into a project.
.EXAMPLE   .\setup.ps1 -List
.EXAMPLE   .\setup.ps1 -Skills refactor,safe-feature-implementation
.EXAMPLE   .\setup.ps1 -Categories qa,ux -Target C:\proj\.windsurf\skills
#>
param(
    [string[]]$Skills = @(),
    [string[]]$Categories = @(),
    [string]$Target = ".claude\skills",
    [string]$Repo = "https://github.com/praveen9392/prompts.git",
    [string]$Ref = "main",
    [switch]$List
)
$ErrorActionPreference = "Stop"
if (-not ($List -or $Skills -or $Categories)) { throw "Use -List, -Skills, or -Categories (see README.md)." }

function Invoke-Git { $ErrorActionPreference = "Continue"; git @args; if ($LASTEXITCODE) { throw "git $($args[0]) failed." } }

$tmp = Join-Path ([IO.Path]::GetTempPath()) ("skills-" + [guid]::NewGuid().ToString("N"))
try {
    # Shallow, blob-less, sparse clone into a temp folder: nothing else is downloaded.
    Invoke-Git clone --quiet --depth 1 --branch $Ref --filter=blob:none --sparse $Repo $tmp | Out-Null

    $all = Invoke-Git -C $tmp ls-tree -r --name-only HEAD |
        Where-Object { $_ -match '^[^/]+/[^/]+/SKILL\.md$' } |
        ForEach-Object { ($_ -replace '/SKILL\.md$', '') }

    if ($List) { $all | Sort-Object | ForEach-Object { $_ }; return }

    $pick = $all | Where-Object { $c, $n = $_ -split '/'; ($Categories -contains $c) -or ($Skills -contains $n) }
    if (-not $pick) { throw "No matching skills. Run .\setup.ps1 -List to see what exists." }
    $Skills | Where-Object { $s = $_; -not ($all | Where-Object { ($_ -split '/')[1] -eq $s }) } |
        ForEach-Object { Write-Warning "Skill not found: $_" }

    Invoke-Git -C $tmp sparse-checkout set --cone @($pick) | Out-Null
    New-Item -ItemType Directory -Force $Target | Out-Null
    foreach ($p in $pick) {
        $dest = Join-Path $Target (Split-Path $p -Leaf)
        if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
        Copy-Item (Join-Path $tmp $p) $dest -Recurse
        Write-Host "Installed $p -> $dest"
    }
}
finally { if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force -ErrorAction SilentlyContinue } }
