# Trivy — кескіндегі осалдықтарды сканерлеу (8-компонент: Қауіпсіздік)
# Нәтиже docs/trivy-<нұсқа>.txt файлына сақталады (қорғауға дәлел).
# Қолдану:  .\scripts\scan.ps1 -Version 1.1.0
param([string]$Version = "1.1.0")

New-Item -ItemType Directory -Force -Path docs | Out-Null
$out = "docs/trivy-$Version.txt"

docker run --rm `
  -v //var/run/docker.sock:/var/run/docker.sock `
  -v trivy-cache:/root/.cache/ `
  aquasec/trivy:latest image --severity HIGH,CRITICAL --no-progress `
  "autoservice-api:$Version" | Tee-Object -FilePath $out

Write-Host "`nНәтиже сақталды: $out" -ForegroundColor Green
