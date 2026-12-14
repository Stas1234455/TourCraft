$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
function Run-Git { & git @args; if ($LASTEXITCODE -ne 0) { throw "Git failed: $args" } }
function Run-Gh { & gh @args; if ($LASTEXITCODE -ne 0) { throw "GitHub CLI failed: $args" } }
try {
    if (!(Get-Command git -ErrorAction SilentlyContinue)) { throw 'Install Git: https://git-scm.com/download/win' }
    if (!(Get-Command gh -ErrorAction SilentlyContinue)) { throw 'Install GitHub CLI: winget install --id GitHub.cli -e ; then reopen PUBLISH.bat' }
    if (!(Get-Command node -ErrorAction SilentlyContinue)) { throw 'Install Node.js LTS: https://nodejs.org/' }
    & npm test
    if ($LASTEXITCODE -ne 0) { throw 'Local tests failed; nothing was published.' }
    & gh auth status --hostname github.com
    if ($LASTEXITCODE -ne 0) { Run-Gh auth login --hostname github.com --git-protocol https --web }
    $owner = (& gh api user --jq .login).Trim()
    if ($LASTEXITCODE -ne 0 -or $owner -ne 'Stas1234455') { throw "Wrong GitHub account: $owner. Sign in as Stas1234455." }
    $repo = "$owner/TourCraft"
    Write-Host "Target: https://github.com/$repo (public). No other repository will be modified."
    Write-Host 'Before publishing: verify the redistribution rights for the dataset and all photos in README.'
    if ((Read-Host 'Type YES only if you have verified these rights and want to publish') -cne 'YES') { Write-Host 'Publication cancelled.'; return }
    if (Test-Path .git) { throw 'A local .git directory already exists. Do not reinitialize or overwrite it. Check the existing repository manually.' }
    & gh repo view $repo --json name 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { throw 'TourCraft already exists. To protect its contents, this script does not overwrite it.' }
    Run-Gh auth setup-git
    Run-Git init -b main
    & git config user.name 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) { Run-Git config --local user.name $owner }
    & git config user.email 2>$null | Out-Null
    if ($LASTEXITCODE -ne 0) {
        $id = (& gh api user --jq .id).Trim()
        if ($LASTEXITCODE -ne 0) { throw 'Could not get account ID.' }
        Run-Git config --local user.email "$id+$owner@users.noreply.github.com"
    }
    Run-Git add --all
    Run-Git commit -m 'Import TourCraft 3.3 static educational portal'
    Run-Gh repo create $repo --public --source=. --remote=origin --push --description 'TourCraft educational travel recommendation portal'
    Run-Gh api --method POST "repos/$repo/pages" -f 'source[branch]=main' -f 'source[path]=/'
    $site = (& gh api "repos/$repo/pages" --jq .html_url).Trim()
    if ($LASTEXITCODE -ne 0 -or !$site.StartsWith('https://')) { throw 'Pages URL was not returned. Check repository Settings > Pages.' }
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::AppendAllText((Join-Path (Get-Location) 'README.md'), "`n## GitHub`n- Repository: https://github.com/$repo`n- GitHub Pages: $site`n- Notebook: https://colab.research.google.com/github/$repo/blob/main/scripts/prepare_data.ipynb (open the notebook, execute with the source CSV, and save the executed copy separately).`n", $utf8)
    Run-Git add README.md
    Run-Git commit -m 'Document configured Pages and notebook links'
    Run-Git push origin main
    Write-Host "Repository: https://github.com/$repo"
    Write-Host "Configured Pages URL: $site (deployment status must still be checked)."
    & gh api "repos/$repo/pages/builds/latest" --jq .status
    Start-Process $site
    Write-Host 'Verify the live website, complete the course checklist, and only then create tag v1.0 using git tag -a v1.0 -m "Course submission" and git push origin v1.0.'
    Write-Host 'This script does not fabricate 20 commits, 3 merged PRs, or browser test results.'
} catch {
    Write-Host $_.Exception.Message -ForegroundColor Red
    Write-Host 'Stopped. No existing remote project was intentionally overwritten. If a repository was already created, continue from its current state; do not delete or force push.'
    exit 1
}
