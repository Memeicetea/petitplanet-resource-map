#requires -Version 7.3
[CmdletBinding()]
param([string]$ReleaseZip, [switch]$LauncherOnly, [switch]$WithoutIcons)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path "$PSScriptRoot\..\..").Path
if ($ReleaseZip) { $ReleaseZip = (Resolve-Path -LiteralPath $ReleaseZip).Path }
Push-Location $root
try {
    $project = ([xml](Get-Content launcher/ResourceMapLauncher.csproj -Raw)).Project.PropertyGroup
    $version = $project.Version
    if ($version -notmatch '^\d+\.\d+\.\d+(\.\d+)?$') { throw "Invalid upstream version $version" }
    $upstream = "v$version"
    $label = "$upstream-MemeIcetea"
    if ((Get-Content update.json -Raw | ConvertFrom-Json).version -ne $upstream) {
        throw "update.json does not match $upstream"
    }
    $dist = New-Item -ItemType Directory -Force -Path "dist\$label"
    $stage = New-Item -ItemType Directory -Path "_build\meme-$([guid]::NewGuid().ToString('N'))" -Force
    $exe = Join-Path $dist.FullName 'PetitPlanet Map.exe'

    # Stamp only staged UI files. Leave upstream version lines mergeable.
    Copy-Item launcher/Assets,launcher/app.manifest,"$PSScriptRoot/Wpf.proj" $stage.FullName -Recurse
    foreach ($file in Get-ChildItem launcher/*.xaml,launcher/*.cs) {
        $text = [IO.File]::ReadAllText($file.FullName).Replace($upstream, $label)
        [IO.File]::WriteAllText((Join-Path $stage.FullName $file.Name), $text)
    }
    @"
using System.Reflection;
[assembly:AssemblyVersion("$($project.AssemblyVersion)")]
[assembly:AssemblyFileVersion("$($project.FileVersion)")]
[assembly:AssemblyInformationalVersion("$label")]
[assembly:AssemblyProduct("$($project.Product)")]
[assembly:AssemblyCompany("$($project.Company)")]
[assembly:System.Runtime.Versioning.TargetFramework(".NETFramework,Version=v4.8")]
"@ | Set-Content (Join-Path $stage.FullName 'Version.cs')
    $framework = "$env:windir\Microsoft.NET\Framework64\v4.0.30319"
    & "$framework\MSBuild.exe" "$stage\Wpf.proj" '/t:ResolveReferences;PrepareResources' /p:PlatformTarget=x64 /v:q /nologo |
        Where-Object { $_ -notmatch 'MSB3644' }
    if ($LASTEXITCODE) { throw 'WPF resource generation failed' }
    & pwsh -NoProfile -File "$PSScriptRoot/Compile.ps1" -Stage $stage.FullName -OutputFile $exe
    if ($LASTEXITCODE -or (Get-Item $exe).VersionInfo.ProductVersion -ne $label) { throw 'Launcher build failed' }
    Write-Output "$label  $exe"
    if (!$LauncherOnly) {
        if (!$ReleaseZip) { $ReleaseZip = "_build\upstream\$upstream.zip" }
        $options = @()
        if ($WithoutIcons) { $options += '--without-icons' }
        & .\runtime\python.exe -X utf8 "$PSScriptRoot/package.py" $upstream $ReleaseZip @options
        if ($LASTEXITCODE) { throw 'Portable package failed' }
    }
} finally {
    Pop-Location
}
