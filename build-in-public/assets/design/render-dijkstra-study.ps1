$ErrorActionPreference='Stop'
$workspaceRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
Add-Type -AssemblyName System.Drawing
foreach($slideNumber in 1,2){
 $inputFile=Join-Path $PSScriptRoot ".audit/dijkstra-$slideNumber.svg"
 $name=if($slideNumber -eq 1){'dijkstra-passo-a-passo'}else{'dijkstra-passo-a-passo-02'}
 $outputFile=Join-Path $workspaceRoot "estudo/$name.png"
 $profile=Join-Path $PSScriptRoot '.audit/chrome-dijkstra'
 $url=([uri]$inputFile).AbsoluteUri
 $arguments=@('--headless=new','--disable-gpu','--hide-scrollbars','--no-first-run','--no-default-browser-check','--virtual-time-budget=5000',"--user-data-dir=`"$profile`"","--screenshot=`"$outputFile`"",'--window-size=1080,1350',$url)
 $render=Start-Process -FilePath 'C:/Program Files/Google/Chrome/Application/chrome.exe' -ArgumentList $arguments -WindowStyle Hidden -Wait -PassThru
 if($render.ExitCode -ne 0 -or !(Test-Path -LiteralPath $outputFile)){throw "Dijkstra slide $slideNumber render failed"}
 $source=[Drawing.Image]::FromFile($outputFile)
 $preview=New-Object Drawing.Bitmap(360,450)
 $graphics=[Drawing.Graphics]::FromImage($preview)
 $graphics.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
 $graphics.DrawImage($source,0,0,360,450)
 $preview.Save((Join-Path $workspaceRoot "estudo/$name-360.png"),[Drawing.Imaging.ImageFormat]::Png)
 $graphics.Dispose();$preview.Dispose();$source.Dispose()
 Write-Output "Rendered $name and 360px preview."
}
