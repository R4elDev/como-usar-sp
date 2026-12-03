param([string]$Only,[switch]$FinalHeroes)
$ErrorActionPreference='Stop'
$designRoot=$PSScriptRoot
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$targets=@(@('post01-A2',1080,1350),@('tipografia',3240,1300))
for($i=0;$i -lt 6;$i++){$targets+=,@("specimen-$i",1080,650)}
if($Only){
 if($Only -eq 'series'){$targets=@(@('post02-hero',1080,1350),@('post03-hero',1080,1350))}
 elseif($Only -eq 'post01-A3'){$targets=@(,@('post01-A3',1080,1350))}
 elseif($Only -eq 'post04'){$targets=@(,@('post04-hero',1080,1350))}
 elseif($Only -eq 'post05'){$targets=@(,@('post05-hero',1080,1350))}
 else{throw 'Only accepts post01-A3, series, post04 or post05'}
}
$outputFiles=@{}
if($FinalHeroes -and $Only -ne 'series'){throw 'FinalHeroes requires -Only series and never renders post 01'}
foreach($target in $targets){
 $name=$target[0]; $width=$target[1]; $height=$target[2]
 $sourceFile=Join-Path $designRoot "$name.html"
 $outputFile=Join-Path $designRoot "proposals/$name.png"
 if($FinalHeroes){
  $postFolder=if($name -eq 'post02-hero'){'02-antes-de-codar-escopo-em-skills'}else{'03-meu-time-de-agentes'}
  $outputFile=[IO.Path]::GetFullPath((Join-Path $designRoot "../../posts/$postFolder/prints/hero.png"))
 }
 if($Only -eq 'post04'){
  $post04Folder=Join-Path $designRoot '../../posts/04-dia-1-o-que-construimos/prints'
  New-Item -ItemType Directory -Force $post04Folder | Out-Null
  $outputFile=[IO.Path]::GetFullPath((Join-Path $post04Folder 'hero.png'))
 }
 if($Only -eq 'post05'){
  $post05Folder=Join-Path $designRoot '../../posts/05-dia-2-dados-que-enganam/prints'
  New-Item -ItemType Directory -Force $post05Folder | Out-Null
  $outputFile=[IO.Path]::GetFullPath((Join-Path $post05Folder 'hero.png'))
 }
 $outputFiles[$name]=$outputFile
 $profile=Join-Path $designRoot '.audit/chrome-render'
 $url=([uri]$sourceFile).AbsoluteUri
 $arguments=@('--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--virtual-time-budget=5000',"--user-data-dir=`"$profile`"","--screenshot=`"$outputFile`"","--window-size=$width,$height",$url)
 $process=Start-Process -FilePath $chrome -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
 if($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $outputFile)){throw "Render failed: $name ($($process.ExitCode))"}
 Write-Output "Rendered $name"
}
Add-Type -AssemblyName System.Drawing
foreach($target in $targets){
 $name=$target[0]; $sourceFile=$outputFiles[$name]
 $original=[Drawing.Image]::FromFile($sourceFile)
 $small=New-Object Drawing.Bitmap(360,([int][Math]::Round($original.Height*360/$original.Width)))
 $graphics=[Drawing.Graphics]::FromImage($small)
 $graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $graphics.DrawImage($original,0,0,$small.Width,$small.Height)
 $smallFile=if($FinalHeroes -or $Only -eq 'post04' -or $Only -eq 'post05'){Join-Path ([IO.Path]::GetDirectoryName($sourceFile)) 'hero-360.png'}else{Join-Path $designRoot "proposals/$name-360.png"}
 $small.Save($smallFile,[Drawing.Imaging.ImageFormat]::Png)
 $graphics.Dispose();$small.Dispose();$original.Dispose()
}
