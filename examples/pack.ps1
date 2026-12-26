# Build one importable archive per plugin. Run from Windows PowerShell 5.1 or PowerShell 7.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
$output = Join-Path $PSScriptRoot 'packages'
[void][IO.Directory]::CreateDirectory($output)
$slugs = @{}
foreach ($folder in Get-ChildItem -LiteralPath $PSScriptRoot -Directory) {
    $manifest = Join-Path $folder.FullName 'manifest.json'
    if (!(Test-Path -LiteralPath $manifest -PathType Leaf)) { continue }
    $meta = Get-Content -LiteralPath $manifest -Raw -Encoding UTF8 | ConvertFrom-Json
    $slug = $meta.slug
    if ($meta.manifest_version -ne 1 -or $slug -notmatch '^[a-z0-9][a-z0-9._-]*$' -or
        $slugs.ContainsKey($slug) -or !$meta.injects.Main) { throw "Invalid or duplicate plugin: $manifest" }
    $slugs[$slug] = $true
    $files = @('manifest.json')
    foreach ($item in $meta.injects.Main) {
        if ($item.file -notmatch '^[a-z0-9_.-]+\.js$' -or $files -contains $item.file) {
            throw "Invalid or duplicate script in $manifest"
        }
        $files += $item.file
    }
    $memory = [IO.MemoryStream]::new()
    try {
        $zip = [IO.Compression.ZipArchive]::new($memory, [IO.Compression.ZipArchiveMode]::Create, $true)
        try {
            foreach ($name in $files) {
                $file = Get-Item -LiteralPath (Join-Path $folder.FullName $name)
                if ($file.Name -cne $name -or ($file.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
                    throw "Check script name and file type: $name"
                }
                $entry = $zip.CreateEntry($name)
                $entry.LastWriteTime = [DateTimeOffset]::new(2000, 1, 1, 0, 0, 0, [TimeSpan]::Zero)
                $stream = $entry.Open()
                try {
                    $data = [IO.File]::ReadAllBytes($file.FullName)
                    $stream.Write($data, 0, $data.Length)
                } finally { $stream.Dispose() }
            }
        } finally { $zip.Dispose() }
        if ($memory.Length -gt 8MB) { throw "Plugin exceeds 8 MiB: $slug" }
        $target = Join-Path $output "$slug.zip"
        [IO.File]::WriteAllBytes($target, $memory.ToArray())
        Write-Output $target
    } finally { $memory.Dispose() }
}
