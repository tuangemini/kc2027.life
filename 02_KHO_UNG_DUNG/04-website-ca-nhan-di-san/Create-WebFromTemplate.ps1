param (
    [Parameter(Mandatory = $true)][string]$NewRepoName,
    [Parameter(Mandatory = $false)][string]$WebTitle,
    [Parameter(Mandatory = $false)][string]$TemplateRepo = "tuanktcs/web-template-standard"
)
if (-not $WebTitle) { $WebTitle = $NewRepoName -replace "-", " " }
Write-Host "BAT DAU TAO WEBSITE: $NewRepoName" -ForegroundColor Yellow
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { Write-Error "Chua co GitHub CLI (gh)."; exit 1 }
gh repo create $NewRepoName --template $TemplateRepo --public --clone
if ($LASTEXITCODE -ne 0) { exit 1 }
Set-Location $NewRepoName
if (Test-Path "index.html") {
    $c = Get-Content "index.html" -Raw -Encoding UTF8
    $c = $c -replace "<title>.*?</title>", "<title>$WebTitle</title>"
    $c = $c -replace "TEMPLATE_WEB_TITLE", $WebTitle
    $c = $c -replace "TEMPLATE_REPO_NAME", $NewRepoName
    [System.IO.File]::WriteAllText((Join-Path (Get-Location) "index.html"), $c, [System.Text.Encoding]::UTF8)
    git add index.html
    git commit -m "Auto-setup: $WebTitle"
    git push origin main
}
gh repo edit --enable-pages --pages-branch main
$ghUser = gh api user --jq .login
Write-Host "HOAN TAT: https://$ghUser.github.io/$NewRepoName/" -ForegroundColor Green
