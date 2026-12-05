$ErrorActionPreference='Stop'
$workspaceRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
$outputFolder=Join-Path $workspaceRoot 'posts/06-dia-3-primeira-conversa/prints'
New-Item -ItemType Directory -Force $outputFolder | Out-Null
Add-Type -AssemblyName System.Drawing
foreach($name in @('hero','comunicacao')){
 $inputFile=Join-Path $PSScriptRoot "post06-$name.svg"
 $outputFile=Join-Path $outputFolder "$name.png"
 $profile=Join-Path $PSScriptRoot '.audit/chrome-post06'
 $url=([uri]$inputFile).AbsoluteUri
 $arguments=@('--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--virtual-time-budget=5000',"--user-data-dir=`"$profile`"","--screenshot=`"$outputFile`"",'--window-size=1080,1350',$url)
 $render=Start-Process -FilePath 'C:/Program Files/Google/Chrome/Application/chrome.exe' -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
 if($render.ExitCode -ne 0 -or !(Test-Path -LiteralPath $outputFile)){throw "Render failed: $name"}
 $source=[Drawing.Image]::FromFile($outputFile)
 $preview=New-Object Drawing.Bitmap(360,450)
 $graphics=[Drawing.Graphics]::FromImage($preview)
 $graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $graphics.DrawImage($source,0,0,360,450)
 $preview.Save((Join-Path $outputFolder "$name-360.png"),[Drawing.Imaging.ImageFormat]::Png)
 $graphics.Dispose();$preview.Dispose();$source.Dispose()
 Write-Output "Rendered post 06 $name and 360px preview."
}
