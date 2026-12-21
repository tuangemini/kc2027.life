param (
    [Parameter(Mandatory = $false)][string]$NewRepoName = "website-di-san-cua-toi",
    [Parameter(Mandatory = $false)][string]$WebTitle = "Di San So Ca Nhan — KC2027.life",
    [Parameter(Mandatory = $false)][string]$AuthorName = "Hoc Vien Diamond xAI 2027",
    [Parameter(Mandatory = $false)][string]$OutputDir = "",
    [Parameter(Mandatory = $false)][switch]$DryRun,
    [Parameter(Mandatory = $false)][switch]$NoOpen
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

# Tim mau website_di_san_mau.html ngay trong hop ung dung (khong goi repo 404 ngoai!)
$TemplateFile = Join-Path $ScriptDir "website_di_san_mau.html"
if (-not (Test-Path $TemplateFile)) {
    $TemplateFile = Join-Path $ScriptDir "core\website_di_san_mau.html"
}
if (-not (Test-Path $TemplateFile)) {
    Write-Error "Khong tim thay tep mau website_di_san_mau.html trong $ScriptDir"
    exit 1
}

if (-not $OutputDir) {
    $BaseRoot = if (Test-Path "D:\") { "D:\KTCS_Website_Di_San" } else { Join-Path $env:USERPROFILE "KTCS_Website_Di_San" }
    $OutputDir = Join-Path $BaseRoot $NewRepoName
}

New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
$IndexOut = Join-Path $OutputDir "index.html"
$Content = Get-Content -Path $TemplateFile -Raw -Encoding UTF8
$Content = $Content -replace "Di Sản Số Cá Nhân — Website Thương Hiệu Tử Tế", $WebTitle
$Content = $Content -replace "Nguyễn Văn Minh", $AuthorName
[System.IO.File]::WriteAllText($IndexOut, $Content, [System.Text.UTF8Encoding]::new($false))
[System.IO.File]::WriteAllText((Join-Path $OutputDir ".nojekyll"), "", [System.Text.UTF8Encoding]::new($false))

$Readme = @"
# $WebTitle

- Chu so huu: $AuthorName
- Duoc khoi tao tu mau chuan **Website Ca Nhan Di San** (https://kc2027.life)
- Cach dua len GitHub Pages mien phi:
  1. Mo file index.html bang trinh duyet -> chinh noi dung trong nut Mo Rong Chuyen Sau -> bam Tai Website index.html.
  2. Tai file index.html va .nojekyll len kho GitHub Public cua ban -> bat Settings -> Pages -> Branch: main.
"@
[System.IO.File]::WriteAllText((Join-Path $OutputDir "README.md"), $Readme, [System.Text.UTF8Encoding]::new($false))

if (-not $DryRun) {
    if (Get-Command git -ErrorAction SilentlyContinue) {
        if (-not (Test-Path (Join-Path $OutputDir ".git"))) {
            git -C $OutputDir init -b main | Out-Null
        }
        Write-Host "[GIT] Da khoi tao kho Git cuc bo san sang tai: $OutputDir" -ForegroundColor Cyan
    }
    if (Get-Command gh -ErrorAction SilentlyContinue) {
        Write-Host "[GOI Y] May ban co san GitHub CLI (gh). Ban co the day len GitHub Pages khi da dang nhap gh auth login." -ForegroundColor Yellow
    } else {
        Write-Host "[LUU Y] Chua cai GitHub CLI (gh) — khong sao! Website cua ban da san sang 100% tai: $IndexOut" -ForegroundColor Yellow
    }
    if (-not $NoOpen) {
        Start-Process $IndexOut
    }
}

Write-Host "[HOAN TAT] Da tao Website Ca Nhan Di San sach dep tai: $IndexOut" -ForegroundColor Green
