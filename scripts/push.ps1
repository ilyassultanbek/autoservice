# Кескінді Docker Hub-қа нақты нұсқамен жіберу (4-компонент: Registry)
# Қолдану:
#   docker login
#   .\scripts\push.ps1 -User <dockerhub_логин> -Version 1.0.0
#   .\scripts\push.ps1 -User <dockerhub_логин> -Version 1.1.0
param(
    [Parameter(Mandatory = $true)] [string]$User,
    [Parameter(Mandatory = $true)] [string]$Version
)

$local  = "autoservice-api:$Version"
$remote = "$User/autoservice-api:$Version"

docker image inspect $local *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Локальді кескін жоқ: $local. Алдымен build жасаңыз." -ForegroundColor Red
    exit 1
}

docker tag $local $remote
docker push $remote
Write-Host "Жіберілді: $remote" -ForegroundColor Green
