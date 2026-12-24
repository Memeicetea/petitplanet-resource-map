param([string]$Stage, [string]$OutputFile)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $Stage
$w="$env:windir\Microsoft.NET\Framework64\v4.0.30319"
Add-Type -Path "$PSHOME\Microsoft.CodeAnalysis.dll","$PSHOME\Microsoft.CodeAnalysis.CSharp.dll"
$refList='mscorlib System System.Core System.Xaml WPF\WindowsBase WPF\PresentationCore WPF\PresentationFramework System.Drawing System.Windows.Forms System.Xml System.Xml.Linq System.IO.Compression.FileSystem System.Net.Http System.IO.Compression System.Runtime.Serialization' -split ' '
$refs=[Microsoft.CodeAnalysis.MetadataReference[]]($refList | ForEach-Object {[Microsoft.CodeAnalysis.MetadataReference]::CreateFromFile("$w\$_.dll")})
$src=[Microsoft.CodeAnalysis.SyntaxTree[]](Get-ChildItem *.cs,obj/Debug/*.cs | ForEach-Object {[Microsoft.CodeAnalysis.CSharp.CSharpSyntaxTree]::ParseText([IO.File]::ReadAllText($_.FullName),$null,$_.Name)})
$opt=[Microsoft.CodeAnalysis.CSharp.CSharpCompilationOptions]::new([Microsoft.CodeAnalysis.OutputKind]::WindowsApplication).WithPlatform([Microsoft.CodeAnalysis.Platform]::X64).WithOptimizationLevel([Microsoft.CodeAnalysis.OptimizationLevel]::Release)
$comp=[Microsoft.CodeAnalysis.CSharp.CSharpCompilation]::Create('ResourceMapLauncher',$src,$refs,$opt)
$ico=[IO.File]::OpenRead("$PWD\Assets\app.ico")
$man=[IO.File]::OpenRead("$PWD\app.manifest")
$win=$comp.CreateDefaultWin32Resources($true,$false,$man,$ico)
Add-Type 'public static class MapRes {public static string Path; public static System.Func<System.IO.Stream> Open = () => System.IO.File.OpenRead(Path);}'
[MapRes]::Path="$PWD\obj\Debug\ResourceMapLauncher.g.resources"
$res=[Microsoft.CodeAnalysis.ResourceDescription]::new('ResourceMapLauncher.g.resources',[MapRes]::Open,$true)
$out=[IO.MemoryStream]::new()
$r=$comp.Emit($out,$null,$null,$win,[Microsoft.CodeAnalysis.ResourceDescription[]]@($res))
if(!$r.Success){$r.Diagnostics | Where-Object Severity -eq Error | Select-Object -First 10 | ForEach-Object {$_.ToString()}; exit 1}
[IO.File]::WriteAllBytes($OutputFile,$out.ToArray())
