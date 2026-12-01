param([string]$Only)
$ErrorActionPreference='Stop'
$designRoot=$PSScriptRoot
$chrome='C:/Program Files/Google/Chrome/Application/chrome.exe'
$targets=@(@('post01-A2',1080,1350),@('tipografia',3240,1300))
for($i=0;$i -lt 6;$i++){$targets+=,@("specimen-$i",1080,650)}
if($Only){
 if($Only -eq 'series'){$targets=@(@('post02-hero',1080,1350),@('post03-hero',1080,1350))}
 elseif($Only -eq 'post01-A3'){$targets=@(,@('post01-A3',1080,1350))}
 else{throw 'Only accepts post01-A3 or series'}
}
foreach($target in $targets){
 $name=$target[0]; $width=$target[1]; $height=$target[2]
 $sourceFile=Join-Path $designRoot "$name.html"
 $outputFile=Join-Path $designRoot "proposals/$name.png"
 $profile=Join-Path $designRoot '.audit/chrome-render'
 $url=([uri]$sourceFile).AbsoluteUri
 $arguments=@('--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--virtual-time-budget=5000',"--user-data-dir=`"$profile`"","--screenshot=`"$outputFile`"","--window-size=$width,$height",$url)
 $process=Start-Process -FilePath $chrome -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
 if($process.ExitCode -ne 0 -or !(Test-Path -LiteralPath $outputFile)){throw "Render failed: $name ($($process.ExitCode))"}
 Write-Output "Rendered $name"
}
Add-Type -AssemblyName System.Drawing
foreach($target in $targets){
 $name=$target[0]; $sourceFile=Join-Path $designRoot "proposals/$name.png"
 $original=[Drawing.Image]::FromFile($sourceFile)
 $small=New-Object Drawing.Bitmap(360,([int][Math]::Round($original.Height*360/$original.Width)))
 $graphics=[Drawing.Graphics]::FromImage($small)
 $graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $graphics.DrawImage($original,0,0,$small.Width,$small.Height)
 $small.Save((Join-Path $designRoot "proposals/$name-360.png"),[Drawing.Imaging.ImageFormat]::Png)
 $graphics.Dispose();$small.Dispose();$original.Dispose()
}
