#requires -Version 5.1
<#
.SYNOPSIS
    Идемпотентно публикует репозиторий Autopilot на GitHub.

.DESCRIPTION
    Сначала выполняет gh auth status и все локальные проверки: git-корень,
    обязательные отслеживаемые файлы, чистота рабочего дерева, отсутствие
    .env и секретов в публикуемом дереве и истории, ветка main и remote origin.
    Только после этого вносит внешние изменения: при отсутствии репозитория
    создаёт публичный репозиторий с описанием, добавляет описание при
    необходимости, добавляет remote origin (если его нет), пушит ветку main
    с upstream, при необходимости назначает main веткой по умолчанию и
    проверяет результат через gh repo view и git ls-remote.

    Скрипт ничего не коммитит, не создаёт тег и не содержит токенов:
    аутентификация берётся из текущей сессии GitHub CLI (gh auth login).

.PARAMETER Repo
    Репозиторий в формате owner/name. По умолчанию susotoze13-afk/autopilot.

.PARAMETER Description
    Описание репозитория на GitHub.

.PARAMETER Branch
    Публикуемая ветка. По умолчанию main.

.EXAMPLE
    powershell -NoProfile -ExecutionPolicy Bypass -File scripts/publish.ps1
#>
[CmdletBinding()]
param(
    [string]$Repo = "susotoze13-afk/autopilot",
    [string]$Description = "Autopilot — агентский навык и CLI для product-разработки от брифа до работающего проекта",
    [string]$Branch = "main",
    [string]$Remote = "origin"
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

function Get-RemoteRepo {
    param([string]$Name)
    $result = Invoke-Native "gh" @(
        "repo", "view", $Name,
        "--json", "nameWithOwner,isPrivate,description,url,defaultBranchRef"
    )
    if ($result.Code -ne 0) {
        return $null
    }
    $text = Get-OutputText $result
    if ([string]::IsNullOrWhiteSpace($text)) {
        return $null
    }
    try {
        return $text | ConvertFrom-Json
    }
    catch {
        return $null
    }
}

function Normalize-RemoteUrl {
    param([string]$Value)
    $normalized = $Value.Trim().TrimEnd("/").ToLowerInvariant()
    if ($normalized.EndsWith(".git")) {
        $normalized = $normalized.Substring(0, $normalized.Length - 4)
    }
    return $normalized
}

function Test-EnvPath {
    param([string]$Path)
    $normalized = $Path.Trim().Replace("\", "/")
    if ([string]::IsNullOrWhiteSpace($normalized)) {
        return $false
    }
    $name = $normalized.Substring($normalized.LastIndexOf("/") + 1).ToLowerInvariant()
    if ($name -eq ".env.example") {
        return $false
    }
    return ($name -eq ".env" -or $name.StartsWith(".env."))
}

function Get-PublishedEnvFiles {
    param([string]$Root)
    $findings = New-Object System.Collections.Generic.List[string]

    $tracked = Invoke-Native "git" @("-C", $Root, "ls-files")
    if ($tracked.Code -ne 0) {
        Fail "Не удалось получить список отслеживаемых файлов git: $(Get-OutputText $tracked)"
    }
    foreach ($line in $tracked.Output) {
        $file = $line.Trim()
        if (Test-EnvPath $file) {
            $findings.Add("файл .env в индексе: $file")
        }
    }

    $history = Invoke-Native "git" @("-C", $Root, "log", "--all", "--pretty=format:", "--name-only")
    if ($history.Code -ne 0) {
        Fail "Не удалось прочитать историю git: $(Get-OutputText $history)"
    }
    foreach ($line in $history.Output) {
        $file = $line.Trim()
        if (Test-EnvPath $file) {
            $findings.Add("файл .env в истории: $file")
        }
    }

    return @($findings | Sort-Object -Unique)
}

function Get-SecretPatterns {
    return @(
        [pscustomobject]@{ Label = "GitHub token"; Regex = 'gh[pousr]_[A-Za-z0-9]{20,}' }
        [pscustomobject]@{ Label = "GitHub fine-grained token"; Regex = 'github_pat_[A-Za-z0-9_]{20,}' }
        [pscustomobject]@{ Label = "OpenAI-style key"; Regex = 'sk-[A-Za-z0-9_-]{20,}' }
        [pscustomobject]@{ Label = "AWS access key"; Regex = 'AKIA[0-9A-Z]{16}' }
        [pscustomobject]@{ Label = "Slack token"; Regex = 'xox[baprs]-[A-Za-z0-9-]{10,}' }
        [pscustomobject]@{ Label = "Private key"; Regex = '-----BEGIN [A-Z ]*PRIVATE KEY-----' }
    )
}

function Get-SecretFindings {
    param([string]$Root)
    $findings = New-Object System.Collections.Generic.List[string]
    $patterns = Get-SecretPatterns

    $commitsResult = Invoke-Native "git" @("-C", $Root, "rev-list", "--all")
    if ($commitsResult.Code -ne 0) {
        Fail "Не удалось прочитать историю коммитов git: $(Get-OutputText $commitsResult)"
    }
    $commits = @($commitsResult.Output | ForEach-Object { $_.Trim() } | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })

    foreach ($pattern in $patterns) {
        $work = Invoke-Native "git" @("-C", $Root, "grep", "-I", "-l", "-E", "-e", $pattern.Regex, "--")
        if ($work.Code -gt 1) {
            Fail "Ошибка сканирования рабочего дерева на секреты: $(Get-OutputText $work)"
        }
        if ($work.Code -eq 0) {
            foreach ($line in $work.Output) {
                $file = $line.Trim()
                if ($file) {
                    $findings.Add("$($pattern.Label): файл $file")
                }
            }
        }

        foreach ($commit in $commits) {
            $history = Invoke-Native "git" @("-C", $Root, "grep", "-I", "-l", "-E", "-e", $pattern.Regex, $commit, "--")
            if ($history.Code -gt 1) {
                Fail "Ошибка сканирования истории на секреты ($commit): $(Get-OutputText $history)"
            }
            if ($history.Code -eq 0) {
                foreach ($line in $history.Output) {
                    $entry = $line.Trim()
                    if ($entry) {
                        $findings.Add("$($pattern.Label): $entry (история)")
                    }
                }
            }
        }
    }

    return @($findings | Sort-Object -Unique)
}

try {
    Require-Command "gh" "Установите GitHub CLI: https://cli.github.com/"
    Require-Command "git" "Установите Git: https://git-scm.com/"

    $auth = Invoke-Native "gh" @("auth", "status")
    if ($auth.Code -ne 0) {
        $authText = Get-OutputText $auth
        if ($authText) {
            Write-Host $authText
        }
        Fail "GitHub CLI не аутентифицирован. Выполните: gh auth login — и повторите запуск."
    }

    # --- Локальные предусловия: ни одного внешнего изменения до их прохождения ---

    $top = Invoke-Native "git" @("rev-parse", "--show-toplevel")
    if ($top.Code -ne 0) {
        Fail "Текущая папка не является git-репозиторием. Запустите скрипт из корня проекта Autopilot."
    }
    $root = Get-OutputText $top

    $required = @("pyproject.toml", "README.md", "LICENSE", "autopilot", "tests", ".autopilot")
    foreach ($item in $required) {
        if (-not (Test-Path -LiteralPath (Join-Path $root $item))) {
            Fail "В корне репозитория нет обязательного элемента: $item. Публикация остановлена."
        }
        $trackedItem = Invoke-Native "git" @("-C", $root, "ls-files", "--", $item)
        if ($trackedItem.Code -ne 0 -or [string]::IsNullOrWhiteSpace((($trackedItem.Output) -join ""))) {
            Fail "Обязательный элемент $item не отслеживается git и не попадёт в push. Закоммитьте его и повторите запуск."
        }
    }

    $status = Invoke-Native "git" @("-C", $root, "status", "--porcelain")
    if ($status.Code -ne 0) {
        Fail "Не удалось проверить состояние рабочего дерева: $(Get-OutputText $status)"
    }
    $dirty = @($status.Output | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
    if ($dirty.Count -gt 0) {
        $preview = @($dirty | Select-Object -First 10) -join [Environment]::NewLine
        if ($dirty.Count -gt 10) {
            $preview += [Environment]::NewLine + "... и ещё $($dirty.Count - 10)"
        }
        Fail "Рабочее дерево не чистое — изменения не попали бы в push. Закоммитьте или уберите их и повторите запуск:`n$preview"
    }

    $envFindings = @(Get-PublishedEnvFiles $root)
    $secretFindings = @(Get-SecretFindings $root)
    $findings = @($envFindings + $secretFindings)
    if ($findings.Count -gt 0) {
        $preview = @($findings | Select-Object -First 20) -join [Environment]::NewLine
        if ($findings.Count -gt 20) {
            $preview += [Environment]::NewLine + "... и ещё $($findings.Count - 20)"
        }
        Fail "В публикуемом дереве или истории найдены .env/секреты — публичная отправка остановлена. Удалите их из индекса и истории (например, git filter-repo) и повторите запуск:`n$preview"
    }

    $branchResult = Invoke-Native "git" @("-C", $root, "branch", "--show-current")
    if ($branchResult.Code -ne 0) {
        Fail "Не удалось определить текущую ветку: $(Get-OutputText $branchResult)"
    }
    $currentBranch = Get-OutputText $branchResult
    if ([string]::IsNullOrWhiteSpace($currentBranch)) {
        Fail "HEAD отсоединён (detached HEAD). Переключитесь на ветку $Branch и повторите запуск."
    }
    if ($currentBranch -ne $Branch) {
        $hasTarget = Invoke-Native "git" @("-C", $root, "show-ref", "--verify", "--quiet", "refs/heads/$Branch")
        if ($hasTarget.Code -eq 0) {
            Fail "Текущая ветка — $currentBranch, а локальная ветка $Branch уже существует. Переключитесь на $Branch и повторите запуск."
        }
        Write-Host "Переименовываю ветку $currentBranch → $Branch..."
        $rename = Invoke-Native "git" @("-C", $root, "branch", "-M", $Branch)
        if ($rename.Code -ne 0) {
            Fail "Не удалось переименовать ветку $currentBranch в ${Branch}: $(Get-OutputText $rename)"
        }
    }

    $url = "https://github.com/$Repo.git"

    $origin = Invoke-Native "git" @("-C", $root, "remote", "get-url", $Remote)
    if ($origin.Code -ne 0) {
        Write-Host "Добавляю remote $Remote → $url"
        $add = Invoke-Native "git" @("-C", $root, "remote", "add", $Remote, $url)
        if ($add.Code -ne 0) {
            Fail "Не удалось добавить remote ${Remote}: $(Get-OutputText $add)"
        }
    }
    else {
        $originUrl = Get-OutputText $origin
        $expected = @(
            Normalize-RemoteUrl $url
            Normalize-RemoteUrl "git@github.com:$Repo.git"
            Normalize-RemoteUrl "ssh://git@github.com/$Repo.git"
        )
        if ($expected -notcontains (Normalize-RemoteUrl $originUrl)) {
            Fail "Remote $Remote указывает на $originUrl, а ожидается $url. Исправьте вручную: git remote set-url $Remote $url"
        }
    }

    Write-Host "Локальные проверки пройдены."

    # --- Внешние изменения: только после всех локальных проверок ---

    $repoInfo = Get-RemoteRepo $Repo
    if ($null -eq $repoInfo) {
        Write-Host "Репозиторий $Repo не найден — создаю публичный репозиторий..."
        $create = Invoke-Native "gh" @(
            "repo", "create", $Repo,
            "--public",
            "--description", $Description
        )
        if ($create.Code -ne 0) {
            # Возможно, репозиторий успел появиться параллельно — перепроверяем.
            $repoInfo = Get-RemoteRepo $Repo
            if ($null -eq $repoInfo) {
                $createText = Get-OutputText $create
                Fail "Не удалось создать репозиторий ${Repo} (код $($create.Code)): $createText"
            }
        }
        else {
            $repoInfo = Get-RemoteRepo $Repo
        }
        if ($null -eq $repoInfo) {
            Fail "Репозиторий $Repo создан, но gh repo view его не видит. Проверьте доступ: gh auth status."
        }
        Write-Host "Репозиторий $Repo создан."
    }
    else {
        Write-Host "Репозиторий $Repo уже существует — использую его."
    }

    if ($repoInfo.isPrivate) {
        Fail "Репозиторий $Repo приватный, а должен быть публичным. Сделайте его публичным: gh repo edit $Repo --visibility public --accept-visibility-change-consequences"
    }

    if ([string]::IsNullOrWhiteSpace([string]$repoInfo.description)) {
        Write-Host "У репозитория нет описания — добавляю..."
        $edit = Invoke-Native "gh" @("repo", "edit", $Repo, "--description", $Description)
        if ($edit.Code -ne 0) {
            Fail "Не удалось задать описание репозитория ${Repo}: $(Get-OutputText $edit)"
        }
    }

    Write-Host "Отправляю ветку $Branch в $Repo..."
    $push = Invoke-Native "git" @("-C", $root, "push", "-u", $Remote, $Branch)
    if ($push.Code -ne 0) {
        Fail "Не удалось отправить ветку ${Branch} (код $($push.Code)): $(Get-OutputText $push)"
    }
    foreach ($line in $push.Output) {
        if (-not [string]::IsNullOrWhiteSpace($line)) {
            Write-Host $line
        }
    }

    $final = Get-RemoteRepo $Repo
    if ($null -eq $final) {
        Fail "После отправки gh repo view $Repo не отвечает. Проверьте доступ: gh auth status."
    }
    if ($final.isPrivate) {
        Fail "Репозиторий $Repo оказался приватным после публикации."
    }
    if ([string]::IsNullOrWhiteSpace([string]$final.description)) {
        Fail "У репозитория $Repo нет описания."
    }

    $defaultName = ""
    if ($null -ne $final.defaultBranchRef) {
        $defaultName = [string]$final.defaultBranchRef.name
    }
    if ($defaultName -ne $Branch) {
        Write-Host "Назначаю ветку $Branch веткой по умолчанию..."
        $editBranch = Invoke-Native "gh" @("repo", "edit", $Repo, "--default-branch", $Branch)
        if ($editBranch.Code -ne 0) {
            Fail "Не удалось назначить ветку $Branch веткой по умолчанию: $(Get-OutputText $editBranch)"
        }
        $final = Get-RemoteRepo $Repo
        if ($null -eq $final) {
            Fail "После смены ветки по умолчанию gh repo view $Repo не отвечает."
        }
    }

    $ls = Invoke-Native "git" @("-C", $root, "ls-remote", $Remote, "refs/heads/$Branch")
    if ($ls.Code -ne 0 -or [string]::IsNullOrWhiteSpace((($ls.Output) -join ""))) {
        Fail "Ветка $Branch не найдена на remote ${Remote} после отправки: $(Get-OutputText $ls)"
    }

    Write-Host "Готово: репозиторий опубликован — $($final.url)" -ForegroundColor Green
    Write-Host "Ветка: $Branch (upstream $Remote/$Branch)"
    exit 0
}
catch {
    Write-Host "ОШИБКА: $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
