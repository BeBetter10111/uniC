# Preview by default. Use -Apply to create local commits.
[CmdletBinding()]
param(
    [switch]$Apply,
    [ValidateRange(1, 1000)]
    [int]$Limit = 1000
)

$ErrorActionPreference = 'Stop'
$groups = @(
    @{ Message = 'chore: ignore local dependencies and build outputs'; Paths = @('.gitignore') }
    @{ Message = 'build: declare compiler and test dependencies'; Paths = @('requirements.txt', 'requirements-dev.txt') }
    @{ Message = 'feat: define the UniC v0.1 grammar'; Paths = @('UniC.g4') }
    @{ Message = 'build: include the generated ANTLR Python parser'; Paths = @('unic/__init__.py', 'unic/generated/__init__.py', 'unic/generated/UniCLexer.py', 'unic/generated/UniCParser.py', 'unic/generated/UniCVisitor.py') }
    @{ Message = 'feat: model source positions, syntax trees and unit arithmetic'; Paths = @('unic/model.py') }
    @{ Message = 'feat: build the AST and lower pipes to calls'; Paths = @('unic/parser.py') }
    @{ Message = 'feat: resolve names and check types, units and returns'; Paths = @('unic/checker.py') }
    @{ Message = 'feat: emit C11 with deferred cleanup at block exits'; Paths = @('unic/emitter.py') }
    @{ Message = 'feat: translate source files and replace output atomically'; Paths = @('unic/compiler.py') }
    @{ Message = 'feat: expose the UniC command line and diagnostics'; Paths = @('unic/__main__.py') }
    @{ Message = 'demo: provide the C logging functions'; Paths = @('demo/log.c') }
    @{ Message = 'demo: calculate speed and force with units and pipes'; Paths = @('demo/demo.uc') }
    @{ Message = 'demo: illustrate an invalid sum of distance and time'; Paths = @('demo/invalid.uc') }
    @{ Message = 'test: cover AST construction and unit arithmetic'; Paths = @('tests/test_ast.py') }
    @{ Message = 'test: verify diagnostics E00 through E09 and output handling'; Paths = @('tests/test_errors.py') }
    @{ Message = 'test: build and run valid programs with GCC'; Paths = @('tests/conftest.py', 'tests/test_programs.py') }
    @{ Message = 'docs: specify UniC syntax, typing and control flow'; Paths = @('LANGUAGE.md') }
    @{ Message = 'docs: explain how to run the live demo on Linux and WSL'; Paths = @('demo/README.md') }
    @{ Message = 'docs: include the editable compiler report and PDF'; Paths = @('submission/UniC-report.docx', 'submission/UniC-report.pdf') }
    @{ Message = 'docs: add presentation slides and speaker notes'; Paths = @('submission/UniC.pptx') }
    @{ Message = 'docs: document setup, testing and parser generation'; Paths = @('README.md') }
    @{ Message = 'chore: add the project commit script'; Paths = @('scripts/commit-project.ps1') }
)

function Invoke-Git {
    param([string[]]$Arguments)
    & git @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "git $($Arguments[0]) failed. Check git status before continuing."
    }
}

Push-Location (Join-Path $PSScriptRoot '..')
try {
    $branch = Invoke-Git -Arguments @('branch', '--show-current')
    if (-not $branch) { throw 'Check out a branch before committing.' }
    Write-Host "Branch: $branch"
    $staged = Invoke-Git -Arguments @('diff', '--cached', '--name-only')
    if ($staged) { throw 'The index already contains staged changes. Finish those first.' }

    $pending = @()
    foreach ($group in $groups) {
        $paths = $group.Paths
        foreach ($path in $paths) {
            if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
                throw "Missing project file: $path"
            }
        }
        $changes = Invoke-Git -Arguments (@('status', '--porcelain=v1', '--untracked-files=all', '--') + $paths)
        if ($changes) { $pending += $group }
    }

    $selected = @($pending | Select-Object -First $Limit)
    Write-Host "$($selected.Count) of $($pending.Count) pending commits selected."
    foreach ($group in $selected) {
        Write-Host ([Environment]::NewLine + $group.Message)
        Write-Host "  $($group.Paths -join ', ')"
        if ($Apply) {
            Invoke-Git -Arguments (@('add', '--') + $group.Paths)
            Invoke-Git -Arguments (@('commit', '--only', '-m', $group.Message, '--') + $group.Paths)
        }
    }
    if (-not $Apply) { Write-Host 'Preview only. Use -Apply to commit locally.' }
} finally {
    Pop-Location
}
