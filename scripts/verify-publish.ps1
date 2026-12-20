#requires -Version 5.1
<#
.SYNOPSIS
    Проверяет публикацию Autopilot на GitHub в чистой временной папке.

.DESCRIPTION
    Проверяет через gh repo view, что репозиторий публичный и имеет описание,
    что ветка main доступна через git ls-remote, делает свежий клон во
    временную папку, создаёт venv, устанавливает пакет командой
    `pip install -e .` и проверяет `python -m autopilot --help`, `ap --help`
    и `ap --version`. Возвращает 0 при успехе и 1 с понятным сообщением при
    недоступном репозитории или ошибке проверки.

    Временная папка удаляется в конце. Токены не запрашиваются и не
    используются: доступ берётся из текущей сессии GitHub CLI / git.

.PARAMETER Repo
    Репозиторий в формате owner/name. По умолчанию susotoze13-afk/autopilot.

.PARAMETER Branch
    Проверяемая ветка. По умолчанию main.

.PARAMETER Python
    Команда Python 3.11+ для создания venv. По умолчанию python.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts/verify-publish.ps1
#>
[CmdletBinding()]
param(
    [string]$Repo = "susotoze13-afk/autopilot",
    [string]$Branch = "main",
    [string]$Python = "python"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = "Stop"

function Fail {
    param([string]$Message)
    throw $Message
}

function Require-Command {
    param([string]$Name, [string]$Hint)
    if (-not (Get-Command $Name -ErrorAction SilentlyContinue)) {
        Fail "$Name не найден в PATH. $Hint"
    }
}

function Invoke-Native {
    param([string]$FilePath, [string[]]$Arguments)
    $previous = $ErrorActionPreference
    $ErrorActionPreference = "Continue"
    try {
        $output = & $FilePath @Arguments 2>&1
        $code = $LASTEXITCODE
    }
    finally {
        $ErrorActionPreference = $previous
    }
    $lines = @($output | ForEach-Object { $_.ToString() })
    return [pscustomobject]@{
        Code   = $code
        Output = $lines
    }
}

function Get-OutputText {
    param($Result)
    return (($Result.Output) -join [Environment]::NewLine).Trim()
}

$exitCode = 0
$tempRoot = $null

try {
    Require-Command "gh" "Установите GitHub CLI: https://cli.github.com/"
    Require-Command "git" "Установите Git: https://git-scm.com/"
    Require-Command $Python "Установите Python 3.11+ и добавьте его в PATH."

    Write-Host "Проверяю репозиторий $Repo через gh repo view..."
    $view = Invoke-Native "gh" @(
        "repo", "view", $Repo,
        "--json", "nameWithOwner,isPrivate,description,url,defaultBranchRef"
    )
    if ($view.Code -ne 0) {
        Fail "Репозиторий $Repo недоступен для gh repo view. Проверьте: gh auth status, доступ к https://github.com/$Repo и подключение к GitHub. $(Get-OutputText $view)"
    }

    $info = $null
    try {
        $info = (Get-OutputText $view) | ConvertFrom-Json
    }
    catch {
        Fail "gh repo view вернул неожиданный ответ для ${Repo}: $(Get-OutputText $view)"
    }
    if ($null -eq $info) {
        Fail "gh repo view не вернул данных о репозитории $Repo."
    }
    if ($info.isPrivate) {
        Fail "Репозиторий $Repo приватный, а должен быть публичным."
    }
    if ([string]::IsNullOrWhiteSpace([string]$info.description)) {
        Fail "У репозитория $Repo нет описания."
    }

    $url = "https://github.com/$Repo.git"
    Write-Host "Проверяю ветку $Branch через git ls-remote..."
    $lsRemote = Invoke-Native "git" @("ls-remote", "--exit-code", "--heads", $url, $Branch)
    if ($lsRemote.Code -ne 0 -or [string]::IsNullOrWhiteSpace((($lsRemote.Output) -join ""))) {
        Fail "Ветка $Branch не найдена или репозиторий $url недоступен для git ls-remote. Проверьте доступ к репозиторию и ветку $Branch."
    }

    $tempRoot = Join-Path ([System.IO.Path]::GetTempPath()) ("autopilot-verify-" + [guid]::NewGuid().ToString("N"))
    $cloneDir = Join-Path $tempRoot "repo"
    $venvDir = Join-Path $tempRoot "venv"
    New-Item -ItemType Directory -Path $tempRoot -Force | Out-Null

    Write-Host "Клонирую $url (ветка $Branch) во временную папку..."
    $clone = Invoke-Native "git" @("clone", "--depth", "1", "--branch", $Branch, $url, $cloneDir)
    if ($clone.Code -ne 0) {
        Fail "Не удалось склонировать $url (ветка $Branch): $(Get-OutputText $clone)"
    }

    $required = @("pyproject.toml", "README.md", "LICENSE", "autopilot", "tests", ".autopilot")
    foreach ($item in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $cloneDir $item))) {
            Fail "В свежем клоне ветки $Branch нет обязательного элемента: $item."
        }
    }

    Write-Host "Создаю виртуальное окружение..."
    $venv = Invoke-Native $Python @("-m", "venv", $venvDir)
    if ($venv.Code -ne 0) {
        Fail "Не удалось создать venv командой $Python -m venv: $(Get-OutputText $venv)"
    }

    $venvScripts = Join-Path $venvDir "Scripts"
    $venvPy = Join-Path $venvScripts "python.exe"
    if (-not (Test-Path -LiteralPath $venvPy)) {
        $venvScripts = Join-Path $venvDir "bin"
        $venvPy = Join-Path $venvScripts "python"
    }
    if (-not (Test-Path -LiteralPath $venvPy)) {
        Fail "В созданном venv не найден python (ни Scripts\python.exe, ни bin/python)."
    }

    Write-Host "Устанавливаю пакет из клона: pip install -e ."
    $install = Invoke-Native $venvPy @(
        "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "-e", $cloneDir
    )
    if ($install.Code -ne 0) {
        Fail "pip install -e . не выполнился (код $($install.Code)): $(Get-OutputText $install)"
    }

    Write-Host "Проверяю python -m autopilot --help..."
    $moduleHelp = Invoke-Native $venvPy @("-m", "autopilot", "--help")
    if ($moduleHelp.Code -ne 0) {
        Fail "python -m autopilot --help завершился с кодом $($moduleHelp.Code): $(Get-OutputText $moduleHelp)"
    }
    if ([string]::IsNullOrWhiteSpace((Get-OutputText $moduleHelp))) {
        Fail "python -m autopilot --help не вывел справку."
    }

    $apExe = $null
    foreach ($candidate in @("ap.exe", "ap.cmd", "ap")) {
        $path = Join-Path $venvScripts $candidate
        if (Test-Path -LiteralPath $path) {
            $apExe = $path
            break
        }
    }
    if ($null -eq $apExe) {
        Fail "В venv не найдена команда ap (console script не установлен)."
    }

    Write-Host "Проверяю ap --help..."
    $apHelp = Invoke-Native $apExe @("--help")
    if ($apHelp.Code -ne 0) {
        Fail "ap --help завершился с кодом $($apHelp.Code): $(Get-OutputText $apHelp)"
    }
    if ([string]::IsNullOrWhiteSpace((Get-OutputText $apHelp))) {
        Fail "ap --help не вывел справку."
    }

    Write-Host "Проверяю ap --version..."
    $apVersion = Invoke-Native $apExe @("--version")
    if ($apVersion.Code -ne 0) {
        Fail "ap --version завершился с кодом $($apVersion.Code): $(Get-OutputText $apVersion)"
    }
    if ([string]::IsNullOrWhiteSpace((Get-OutputText $apVersion))) {
        Fail "ap --version не вывел версию."
    }

    Write-Host "OK: $Repo опубликован и проверен." -ForegroundColor Green
    Write-Host "URL: $($info.url)"
    Write-Host "Ветка: $Branch, описание: $($info.description)"
    Write-Host "Проверено в свежем клоне: pip install -e . (ok), python -m autopilot --help (ok), ap --help (ok), ap --version (ok)."
}
catch {
    Write-Host "ОШИБКА: $($_.Exception.Message)" -ForegroundColor Red
    $exitCode = 1
}
finally {
    if ($null -ne $tempRoot -and (Test-Path -LiteralPath $tempRoot)) {
        Remove-Item -LiteralPath $tempRoot -Recurse -Force -ErrorAction SilentlyContinue
    }
}

exit $exitCode
