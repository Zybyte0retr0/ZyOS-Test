$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$line = Get-Content -Raw ISO-SHA256.txt
if ($line -notmatch '^([a-f0-9]{64})  (ZyOS-[a-zA-Z0-9.-]+-x86_64\.iso)\s*$') { throw 'Manifesto invalido' }
$hash = $Matches[1]
$image = $Matches[2]
$file = [IO.Path]::Combine($PSScriptRoot, $image)
if (Test-Path -LiteralPath $file) { throw "A imagem ja existe: $image" }
$tmp = "$file.$([Guid]::NewGuid()).tmp"
try {
  $dst = [IO.File]::Open($tmp, 'CreateNew', 'Write')
  try {
    foreach ($item in Get-Content SHA256SUMS.txt) {
      if ($item -match '^([a-f0-9]{64})  (ZyOS-[a-zA-Z0-9.-]+-x86_64\.iso\.part[0-9]{3})$') {
        $part = $Matches[2]
        $expected = $Matches[1]
        if ((Get-FileHash -LiteralPath $part -Algorithm SHA256).Hash -ne $expected) { throw "Erro em $part" }
        $src = [IO.File]::OpenRead([IO.Path]::Combine($PSScriptRoot, $part))
        try { $src.CopyTo($dst) } finally { $src.Dispose() }
      }
    }
  } finally { $dst.Dispose() }
  if ((Get-FileHash -LiteralPath $tmp -Algorithm SHA256).Hash -ne $hash) { throw 'ISO incompleta' }
  [IO.File]::Move($tmp, $file)
  Write-Output "ISO verificada: $image"
} finally { if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp } }
