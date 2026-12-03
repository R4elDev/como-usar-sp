$ErrorActionPreference='Stop'
$workspaceRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$inputFile=Join-Path $workspaceRoot 'estudo/gtfs-relacoes.svg'
$outputFile=Join-Path $workspaceRoot 'estudo/gtfs-relacoes.png'
$profile=Join-Path $PSScriptRoot '.audit/chrome-gtfs-study'
$url=([uri]$inputFile).AbsoluteUri
$arguments=@('--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--virtual-time-budget=5000',"--user-data-dir=`"$profile`"","--screenshot=`"$outputFile`"",'--window-size=2560,1620',$url)
$render=Start-Process -FilePath 'C:/Program Files/Google/Chrome/Application/chrome.exe' -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
if($render.ExitCode -ne 0 -or !(Test-Path -LiteralPath $outputFile)){throw 'Study diagram render failed'}
Add-Type -AssemblyName System.Drawing
$source=[Drawing.Image]::FromFile($outputFile)
$preview=New-Object Drawing.Bitmap(1600,1013)
$graphics=[Drawing.Graphics]::FromImage($preview)
$graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$graphics.DrawImage($source,0,0,1600,1013)
$preview.Save((Join-Path $PSScriptRoot '.audit/gtfs-study-preview.png'),[Drawing.Imaging.ImageFormat]::Png)
$graphics.Dispose();$preview.Dispose();$source.Dispose()
Write-Output 'Rendered estudo/gtfs-relacoes.png and local notebook-size QA preview.'
