<#
.SYNOPSIS
  Ask the deployed SMID Compass DEV agent one question (UAT by CLI). DEV only, never PROD.

.EXAMPLE
  .\uat-ask.ps1 "¿Cómo saco el pasaporte?"
  .\uat-ask.ps1 "¿Y si también perdí la cédula?" -Session <session> -PreviousResponseId <id>   # follow-up in the same conversation

Needs: Azure CLI and `az login` on the SMID tenant (the account needs access to the DEV Foundry project).
Use only the synthetic inputs of the UAT guide. No real documents or personal data.
#>
param(
    [Parameter(Mandatory, Position = 0)][string]$Message,
    [string]$Session = ("uat-" + [guid]::NewGuid().ToString("N").Substring(0, 8)),
    [string]$PreviousResponseId
)

$ErrorActionPreference = "Stop"
$endpoint = "https://smid-compass-dev-a5bc33.services.ai.azure.com/api/projects/smid-compass/agents/smid-compass-agent-framework/endpoint/protocols/openai/responses?api-version=v1"

$token = az account get-access-token --resource https://ai.azure.com --query accessToken -o tsv
if (-not $token) { throw "No token. Run: az login" }

$body = @{ input = $Message; agent_session_id = $Session }
if ($PreviousResponseId) { $body.previous_response_id = $PreviousResponseId }
$bytes = [Text.Encoding]::UTF8.GetBytes(($body | ConvertTo-Json))

# Invoke-WebRequest + explicit UTF-8: Windows PowerShell 5.1 would otherwise garble accents.
$resp = Invoke-WebRequest -Method Post -Uri $endpoint -Headers @{ Authorization = "Bearer $token" } `
    -ContentType "application/json; charset=utf-8" -Body $bytes -TimeoutSec 180 -UseBasicParsing
$r = [Text.Encoding]::UTF8.GetString($resp.RawContentStream.ToArray()) | ConvertFrom-Json

Write-Host "--- answer ---"
$r.output | Where-Object { $_.type -eq "message" } | ForEach-Object { $_.content | ForEach-Object { $_.text } }
Write-Host "--- for a follow-up: -Session $($r.agent_session_id) -PreviousResponseId $($r.id)  (agent version $($r.agent_reference.version)) ---"
