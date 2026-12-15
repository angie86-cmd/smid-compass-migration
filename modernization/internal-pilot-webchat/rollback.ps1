$ErrorActionPreference = 'Stop'
# Restore the retained Hello World template, keeping the domain, certificate and secrets.
# Restaura Hello World conservando dominio, certificado y secretos.
$app = az containerapp show -g rg-smid-compass-dev -n smid-compass-chat-dev -o json | ConvertFrom-Json
if ($LASTEXITCODE) { throw 'Cannot read DEV app' }
$old = az containerapp revision show -g rg-smid-compass-dev -n smid-compass-chat-dev --revision smid-compass-chat-dev--o8wcwk5 -o json | ConvertFrom-Json
if ($LASTEXITCODE) { throw 'Cannot read retained revision' }
$old.properties.template.revisionSuffix = 'rollback-' + (Get-Date -Format 'MMddHHmmss')
$app.properties.configuration.ingress.targetPort = 80
$secrets = az rest --method post --url "https://management.azure.com$($app.id)/listSecrets?api-version=2025-01-01" -o json | ConvertFrom-Json
if ($LASTEXITCODE) { throw 'Cannot read existing secrets' }
$app.properties.configuration.secrets = $secrets.value
$body = @{properties=@{template=$old.properties.template;configuration=$app.properties.configuration}}
$bodyPath = Join-Path $env:USERPROFILE '.codex/private/smid-internal-pilot/rollback.json'
try {
    $body | ConvertTo-Json -Depth 30 | Set-Content -Encoding utf8 -LiteralPath $bodyPath
    az rest --method patch --url "https://management.azure.com$($app.id)?api-version=2025-01-01" --body "@$bodyPath" --output none
    if ($LASTEXITCODE) { throw 'Rollback failed' }
} finally {
    if (Test-Path -LiteralPath $bodyPath) { Remove-Item -LiteralPath $bodyPath }
}
