# n: the gcloud side of a letter's pair (tel aabc0b94b32f). Local reads only: gcloud info, never a call that reaches the cloud.
# Prints one JSON object with the four answers; the account is never printed, only whether it is set and a short hash.
param([string]$Letter = 'n', [string]$Root = 'C:\Users\elihu\Downloads\x86-mini-emulator\logic')
$env:CLOUDSDK_COMPONENT_MANAGER_DISABLE_UPDATE_CHECK = 'true'   # no update ping to dl.google.com
$env:CLOUDSDK_CORE_DISABLE_USAGE_REPORTING = 'true'
$env:CLOUDSDK_CORE_DISABLE_PROMPTS = '1'
$gi = gcloud info --format=json 2>$null | ConvertFrom-Json
$acct = $gi.config.account
$h = if ($acct) { [BitConverter]::ToString([Security.Cryptography.SHA1]::HashData([Text.Encoding]::UTF8.GetBytes($acct))).Replace('-', '').Substring(0, 8).ToLower() } else { $null }
[ordered]@{
  letter  = $Letter
  side    = 'gcloud'
  version = $gi.basic.version
  who     = [ordered]@{ account_set = [bool]$acct; account_h = $h; config = $gi.config.active_config_name }
  address = [ordered]@{ project = $gi.config.project; universe = $gi.config.universe_domain }
  folder  = [ordered]@{ sdk_root = $gi.installation.sdk_root; config_dir = $gi.config.paths.global_config_dir; logs = $gi.logs.logs_dir }
  read    = [ordered]@{ local = $null; why = 'what an identity may read is IAM, answered only by the cloud; not asked' }
  locale  = ($gi.basic.locale -join ',')
  proxy   = [bool]($gi.env_proxy.PSObject.Properties | Where-Object { $_.Value })
} | ConvertTo-Json -Depth 4
