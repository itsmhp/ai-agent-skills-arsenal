param([Parameter(Mandatory)][string]$WorkDirectory)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$skill=Split-Path -Parent $PSScriptRoot
Import-Module (Join-Path $skill 'scripts\Bri.PowerPoint.psm1') -Force -DisableNameChecking
if(Test-Path -LiteralPath $WorkDirectory){throw 'Use a new evaluation input directory'}
[void][IO.Directory]::CreateDirectory($WorkDirectory)
$map=Get-Content (Join-Path $PSScriptRoot 'starter-map.json') -Raw -Encoding UTF8|ConvertFrom-Json
$trend=[pscustomobject]@{
    id='trend';role='content';title='Antrean contoh turun antarperiode.';source_note='Sumber: data sintetis';notes='Synthetic chart data for preservation tests. This is not an operational report or an official procedure.'
    density='normal';intent='trend';visual_intent='A native editable line chart with three synthetic counts'
    body=@{categories=@('A','B','C');series=@(@{name='Item';values=@(12,9,6)})}
}
$map.slides=@($map.slides[0],$trend,$map.slides[1],$map.slides[2],$map.slides[3])
$map.date='Draft: '+(Get-Date -Format 'yyyy-MM-dd')
$mapPath=Join-Path $WorkDirectory 'fixture-map.json'
$map|ConvertTo-Json -Depth 25|Set-Content -LiteralPath $mapPath -Encoding UTF8
$basePath=Join-Path $WorkDirectory 'fixture-base.pptx'
$sentinelApp=New-Object -ComObject PowerPoint.Application
$sentinel=$null
try {
    $sentinel=$sentinelApp.Presentations.Add(-1)
    $sentinelSlide=$sentinel.Slides.Add(1,12)
    $sentinelShape=$sentinelSlide.Shapes.AddTextbox(1,30,30,500,80)
    $sentinelShape.TextFrame.TextRange.Text='SYNTHETIC OPEN DOCUMENT - DO NOT TOUCH'
    $sentinelId=$sentinelSlide.SlideID
    $sentinelSaved=$sentinel.Saved
    [void](New-BriDeck -MapPath $mapPath -OutputPath $basePath)
    if($sentinel.Slides.Count -ne 1 -or $sentinel.Slides.Item(1).SlideID -ne $sentinelId -or $sentinelShape.TextFrame.TextRange.Text -ne 'SYNTHETIC OPEN DOCUMENT - DO NOT TOUCH' -or $sentinel.Saved -ne $sentinelSaved){throw 'Preexisting synthetic presentation changed'}
}
finally {Close-BriPresentation $sentinel;[void][Runtime.InteropServices.Marshal]::ReleaseComObject($sentinelApp)}

$results=Invoke-BriPowerPoint {
    param($application)
    $presentation=$null
    $result=@{}
    try {
        $presentation=Open-BriCopy $application $basePath
        $cover=$presentation.Slides.Item(1)
        $title=@($cover.Shapes|Where-Object {$_.Name -eq 'bri.title'})[0]
        $title.TextFrame.TextRange.Text='Draft contoh / Rujukan'
        $title.TextFrame.TextRange.Characters(14,8).Font.Color.RGB=ConvertTo-BriColor '7AAED8'
        foreach($role in @('bri.date','bri.subtitle')){@($cover.Shapes|Where-Object {$_.Name -eq $role})[0].TextFrame.TextRange.Text=''}
        $effect=$cover.TimeLine.MainSequence.AddEffect($title,10,0,2)
        $effect.Timing.Duration=0.3
        [void]$presentation.SectionProperties.AddBeforeSlide(1,'Bagian asli')
        [void]$presentation.SectionProperties.AddBeforeSlide(3,'Proses asli')
        $faithful=Join-Path $WorkDirectory 'faithful-source.pptx'
        $presentation.SaveAs($faithful,24)
        $result.faithful=@{input=$faithful;slide_id=$cover.SlideID;shape_id=$title.Id;find='Draft contoh';replace='Ulasan contoh';blank_roles=@('date','subtitle');native_chart_count=1;native_table_count=1}
        Close-BriPresentation $presentation;$presentation=$null

        $presentation=Open-BriCopy $application $basePath
        $cover=$presentation.Slides.Item(1)
        foreach($role in @('bri.date','bri.subtitle')){@($cover.Shapes|Where-Object {$_.Name -eq $role})[0].TextFrame.TextRange.Text=''}
        $slide=$presentation.Slides.Item(3)
        $panel=Add-BriRect $slide 'body.fixture.dark' 48 178 402 114 '091525'
        $panel.ZOrder(1)
        $target=@($slide.Shapes|Where-Object {$_.Name -eq 'bri.body.step_title.0'})[0]
        $target.Left=64;$target.Top=194;$target.Width=358;$target.Height=66
        $target.TextFrame.TextRange.Text='Teks pada panel gelap'
        $target.TextFrame.TextRange.Font.Color.RGB=ConvertTo-BriColor '00529C'
        $step=@($slide.Shapes|Where-Object {$_.Name -eq 'bri.body.step.0'})[0]
        $step.Left=48;$step.Top=178;$step.Width=402;$step.Height=114;$step.Fill.ForeColor.RGB=ConvertTo-BriColor '091525'
        $detail=@($slide.Shapes|Where-Object {$_.Name -eq 'bri.body.step_detail.0'})[0]
        $detail.Left=925;$detail.Top=345;$detail.Width=260;$detail.Height=85
        $detail.TextFrame.TextRange.Text='Teks pindah ke batas slide.'
        $secondary=@($slide.Shapes|Where-Object {$_.Name -eq 'bri.body.step.1'})[0]
        $secondary.Fill.ForeColor.RGB=ConvertTo-BriColor 'FFE7D4'
        $duplicate=Add-BriRect $slide 'body.duplicate' 852 418 20 20 '00529C'
        $repairs=@(
            @{slide_id=$slide.SlideID;shape_id=$target.Id;operation='set_text_color';color='EAF2FC'},
            @{slide_id=$slide.SlideID;shape_id=$detail.Id;operation='set_geometry';x=48;y=345;w=265;h=85},
            @{slide_id=$slide.SlideID;shape_id=$secondary.Id;operation='set_fill';color='F0F4F8'},
            @{slide_id=$slide.SlideID;shape_id=$duplicate.Id;operation='delete_shape'}
        )
        $repair=Join-Path $WorkDirectory 'repair-source.pptx'
        [void]$presentation.SectionProperties.AddBeforeSlide(1,'Sezione sintetis tetap')
        $presentation.SaveAs($repair,24)
        $result.repair=@{input=$repair;edits=$repairs;allow_delete_shape_ids=@("$($slide.SlideID):$($duplicate.Id)")}
        $date=@($cover.Shapes|Where-Object {$_.Name -eq 'bri.date'})[0]
        $result.protected_delete=@{mode='repair';edits=@(@{slide_id=$cover.SlideID;shape_id=$date.Id;operation='delete_shape'});allow_delete_shape_ids=@("$($cover.SlideID):$($date.Id)")}
    }
    finally {Close-BriPresentation $presentation}
    return $result
}
$results.sentinel='PASS: preexisting synthetic open presentation retained its content, identity and unsaved state'
$results|ConvertTo-Json -Depth 25|Set-Content -LiteralPath (Join-Path $WorkDirectory 'fixture-manifest.json') -Encoding UTF8
$results|ConvertTo-Json -Depth 25
