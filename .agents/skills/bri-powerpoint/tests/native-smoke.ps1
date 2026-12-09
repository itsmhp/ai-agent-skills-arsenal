param(
    [string]$WorkDirectory = (Join-Path ([IO.Path]::GetTempPath()) ('bri-native-smoke-' + [guid]::NewGuid().ToString('N'))),
    [switch]$ChartsOnly
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$skill=Split-Path -Parent $PSScriptRoot
Import-Module (Join-Path $skill 'scripts\Bri.PowerPoint.psm1') -Force -DisableNameChecking
if(Test-Path -LiteralPath $WorkDirectory){throw 'Use a new test output directory'}
[void][IO.Directory]::CreateDirectory($WorkDirectory)
$checks=New-Object 'System.Collections.Generic.List[string]'

function Assert-True {
    param([bool]$Condition,[string]$Message)
    if(-not $Condition){throw $Message}
    $checks.Add($Message)
}

function Assert-Rejected {
    param([scriptblock]$Operation,[string]$Expected,[string]$Label)
    $message=''
    try {& $Operation | Out-Null} catch {$message=$_.Exception.Message}
    Assert-True ($message -like "*$Expected*") "$Label rejected correctly"
}

function Write-JsonFixture {
    param($Data,[string]$Name)
    $destination=Join-Path $WorkDirectory $Name
    $Data|ConvertTo-Json -Depth 25|Set-Content -LiteralPath $destination -Encoding UTF8
    return $destination
}

function New-ContentSpec {
    param([string]$Id,[string]$Title,[string]$Intent,$Body,[string]$Density='normal')
    return [ordered]@{id=$Id;role='content';title=$Title;intent=$Intent;density=$Density;source_note='Sumber: data uji sintetis';visual_intent="Demonstrate $Intent using synthetic evidence, not a BRI operational report";notes="Synthetic $Intent demonstration. Verify semantic titles, editable objects, source references, reading order, and contrast. This is not real BRI data.";body=$Body}
}

$emptyTags=New-Object PSObject
$emptyTags|Add-Member -MemberType ScriptMethod -Name Item -Value {param($name) return ''}
Assert-True (Test-BriProtected ([pscustomobject]@{Name='picture';Type=13;Tags=$emptyTags})) 'Source picture protected from repair deletion'
Assert-True (Test-BriProtected ([pscustomobject]@{Name='bri.artwork.detail';Type=1;Tags=$emptyTags})) 'Named source artwork protected'

$map=[ordered]@{mode='brand-safe-rich';date='Draft: '+(Get-Date -Format 'yyyy-MM-dd');classification='Internal | Synthetic demonstration';slides=@()}
$map.slides+=@{id='cover';role='cover';title='Bukti memperjelas keputusan.';subtitle='Contoh internal BRI DS v5';notes='Synthetic demonstration of the BRI internal starter, not an approved corporate template. This fixture validates fonts and protected placeholders.'}
$map.slides+=New-ContentSpec 'trend' 'Antrian turun pada tiga periode uji.' 'trend' @{categories=@('A','B','C');series=@(@{name='Item (sintetis)';values=@(12,9,6)})}
$map.slides+=New-ContentSpec 'ranking' 'Kategori A memiliki nilai tertinggi.' 'ranking' @{categories=@('A','B','C');series=@(@{name='Item (sintetis)';values=@(12,9,6)})}
$map.slides+=New-ContentSpec 'composition' 'Dua bagian membentuk total contoh.' 'composition' @{categories=@('A','B');series=@(@{name='Selesai';values=@(6,8)},@{name='Antrean';values=@(4,2)});total_meaning='Both series count the same synthetic items partitioned into two mutually exclusive states.'}
if(-not $ChartsOnly){
    $map.slides+=New-ContentSpec 'metrics' 'Tiga indikator memberi konteks.' 'metrics' @{items=@(@{value='12 item';label='Masukan';detail='Periode contoh A'},@{value='9 item';label='Proses';detail='Periode contoh B'},@{value='6 item';label='Antrean';detail='Periode contoh C'})}
    $map.slides+=New-ContentSpec 'process' 'Kesiapan dibangun bertahap.' 'process' @{steps=@(@{title='Rancang';detail='Sepakati kebutuhan.'},@{title='Uji';detail='Buktikan kesiapan.'},@{title='Operasi';detail='Pantau hasilnya.'})}
    $map.slides+=New-ContentSpec 'architecture' 'Tiga fungsi saling bergantung.' 'relationships' @{nodes=@(@{id='a';label='Masukan';x=0;y=90;w=232;h=82},@{id='b';label='Pemeriksaan';x=310;y=90;w=232;h=82},@{id='c';label='Hasil';x=620;y=90;w=232;h=82});edges=@(@{from='a';to='b'},@{from='b';to='c'})}
    $map.slides+=New-ContentSpec 'table' 'Setiap tahap mempunyai bukti.' 'table' @{columns=@('Tahap','Bukti');rows=@(@('Rancang','Kebutuhan'),@('Uji','Hasil uji'),@('Operasi','Runbook'))} 'dense'
    $map.slides+=New-ContentSpec 'compare' 'Kedua pilihan menjawab kebutuhan.' 'sides' @{sides=@(@{title='Pilihan A';points=@('Lebih sederhana','Kapasitas terbatas')},@{title='Pilihan B';points=@('Lebih fleksibel','Kontrol tambahan')})}
    $map.slides+=New-ContentSpec 'statement' 'Ukuran yang jelas memperkuat review.' 'takeaway' @{text='Mulai dari bukti.';detail='Hubungkan indikator dengan keputusan yang diperlukan.'} 'sparse'
    $map.slides+=New-ContentSpec 'ideas' 'Tiga pertanyaan membantu tim.' 'ideas' @{items=@(@{title='Dampak';text='Siapa yang terdampak?'},@{title='Bukti';text='Apa yang berubah?'},@{title='Tindakan';text='Apa langkah berikutnya?'})}
    Add-Type -AssemblyName System.Drawing
    $bitmap=New-Object Drawing.Bitmap(1200,600)
    $graphics=[Drawing.Graphics]::FromImage($bitmap)
    $graphics.Clear([Drawing.Color]::White)
    $brush=New-Object Drawing.SolidBrush([Drawing.Color]::FromArgb(0,82,156))
    $graphics.FillRectangle($brush,110,80,980,440)
    $image=Join-Path $WorkDirectory 'synthetic-evidence.png'
    $bitmap.Save($image,[Drawing.Imaging.ImageFormat]::Png)
    $brush.Dispose();$graphics.Dispose();$bitmap.Dispose()
    $map.slides+=New-ContentSpec 'photo' 'Gambar uji tetap tertanam lokal.' 'evidence' @{path='synthetic-evidence.png';alt='A synthetic blue rectangle on white; test fixture, not evidence of a BRI facility';provenance='Original geometric fixture created by native-smoke.ps1';caption='Gambar sintetis untuk menguji penyimpanan dan alt text.'}
    $map.slides+=@{id='section';role='section';title='Langkah berikutnya';subtitle='Ringkas, tinjau, dan perbaiki.';notes='This synthetic section tests native section-layout and footer preservation. It is not a production recommendation.'}
}
$map.slides+=@{id='closing';role='closing';title='Gunakan bukti yang jelas.';subtitle='Tinjau desain sebelum distribusi.';notes='Synthetic closing. Keep the visible sign-off as a native semantic title and retain the date and internal classification footer.'}
$mapPath=Write-JsonFixture $map 'all-patterns.json'
$deck=Join-Path $WorkDirectory 'all-patterns.pptx'
if($ChartsOnly){Write-Host "ChartsOnly artifacts: $WorkDirectory"}
$seed=New-BriDeck -MapPath $mapPath -OutputPath $deck
Assert-True ($seed.Slides -eq $map.slides.Count) 'All mapped slides generated'
Assert-True ($seed.RemovedPlaceholders -eq 0 -and $seed.ProtectedPlaceholderRemovals -eq 0) 'No protected placeholders removed'
$fit=Test-BriFit $deck
Assert-True ($fit.errors.Count -eq 0) 'Native measured text and table fit'
$inspection=Get-BriInspection $deck
$inspection|ConvertTo-Json -Depth 30|Set-Content -LiteralPath (Join-Path $WorkDirectory 'inspection.json') -Encoding UTF8
Assert-True (@($inspection.Slides | ForEach-Object {$_.Shapes | Where-Object {$_.HasChart}}).Count -eq 3) 'Three editable native chart shapes retained'
$dataEdit=Invoke-BriPowerPoint {
    param($application)
    $presentation=$null
    $book=$null
    $stage='open owned chart copy'
    try{
        $presentation=Open-BriCopy $application $deck -WithWindow
        $slides=$presentation.Slides
        $slide=$slides.Item(2)
        $shapes=$slide.Shapes
        $shape=@($shapes | Where-Object {$_.HasChart -eq -1})[0]
        $chart=$shape.Chart
        $chartData=$chart.ChartData
        $stage='activate editable chart workbook'
        $chartData.Activate()
        $book=$chartData.Workbook
        $worksheets=$book.Worksheets
        $sheet=$worksheets.Item(1)
        $cells=$sheet.Cells
        $cell=$cells.Item(2,2)
        $stage='edit and calculate chart worksheet'
        $before=$cell.Value2
        $cell.Value2=13.0
        $sheet.Calculate()
        $after=$cell.Value2
        $chart.Refresh()
        $editedPath=Join-Path $WorkDirectory 'chart-data-edited.pptx'
        $stage='save while embedded workbook remains open'
        $presentation.SaveAs($editedPath,24)
        $stage='close saved embedded workbook'
        $book.Close([bool]$true)
        $book=$null
        $stage='commit chart data after workbook close'
        $presentation.Save()
        return [pscustomobject]@{Before=$before;After=$after;Saved=$editedPath}
    }catch{throw [InvalidOperationException]::new("Chart edit failed during ${stage}: $($_.Exception.Message)",$_.Exception)}
    finally{
        if($null -ne $book){try{$book.Close([bool]$false)}catch{Write-Warning "Owned test workbook cleanup: $($_.Exception.Message)"}}
        Close-BriPresentation $presentation
    }
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive=[IO.Compression.ZipFile]::OpenRead($dataEdit.Saved)
try {
    $reader=New-Object IO.StreamReader($archive.GetEntry('ppt/charts/chart1.xml').Open())
    try {[xml]$chartXml=$reader.ReadToEnd()}finally{$reader.Dispose()}
    $namespace=New-Object Xml.XmlNamespaceManager($chartXml.NameTable)
    $namespace.AddNamespace('c','http://schemas.openxmlformats.org/drawingml/2006/chart')
    $point=$chartXml.SelectSingleNode('//c:ser/c:val/c:numRef/c:numCache/c:pt[@idx="0"]/c:v',$namespace)
    $cachedValue=[double]$point.InnerText
}finally{$archive.Dispose()}
Assert-True ($dataEdit.Before -eq 12 -and $dataEdit.After -eq 13 -and $cachedValue -eq 13) 'Chart workbook edit updates saved native series cache'
if(-not $ChartsOnly){
    $originalHash=(Get-FileHash $deck -Algorithm SHA256).Hash
    $slide=$inspection.Slides[0];$title=@($slide.Shapes|Where-Object {$_.Name -eq 'bri.title'})[0]
    $faithfulChanges=@{mode='strict-faithful';edits=@(@{slide_id=$slide.Id;shape_id=$title.Id;find='memperjelas';replace='mendukung'})}
    $faithfulPath=Write-JsonFixture $faithfulChanges 'faithful-changes.json'
    $faithful=Edit-BriDeck -InputPath $deck -OutputPath (Join-Path $WorkDirectory 'faithful.pptx') -ChangesPath $faithfulPath -Operation Populate
    Assert-True ($faithful.AppliedEdits -eq 1) 'One faithful run replacement applied'
    Assert-True ((Get-FileHash $faithful.Backup -Algorithm SHA256).Hash -eq $originalHash) 'Backup matches source bytes'
    Assert-True ((Get-FileHash $deck -Algorithm SHA256).Hash -eq $originalHash) 'Original deck remains unchanged'
    $repairChanges=@{mode='repair';edits=@(@{slide_id=$slide.Id;shape_id=$title.Id;operation='set_text_color';color='EAF2FC'})}
    $repairPath=Write-JsonFixture $repairChanges 'repair-changes.json'
    $repair=Edit-BriDeck -InputPath $deck -OutputPath (Join-Path $WorkDirectory 'repair.pptx') -ChangesPath $repairPath -Operation Polish
    Assert-True ($repair.AppliedEdits -eq 1) 'Explicit repair color applied'
    $final=Edit-BriDeck -InputPath $deck -OutputPath (Join-Path $WorkDirectory 'final.pptx') -Operation Finalize
    $finalAgain=Edit-BriDeck -InputPath $final.Output -OutputPath (Join-Path $WorkDirectory 'final-again.pptx') -Operation Finalize
    Assert-True ($finalAgain.RemovedPlaceholders -eq 0 -and $finalAgain.AppliedEdits -eq 0) 'Second finalization is non-destructive'
    $deleteChanges=@{mode='repair';edits=@(@{slide_id=$slide.Id;shape_id=$title.Id;operation='delete_shape'});allow_delete_shape_ids=@("$($slide.Id):$($title.Id)")}
    $deletePath=Write-JsonFixture $deleteChanges 'protected-delete.json'
    Assert-Rejected {Edit-BriDeck -InputPath $deck -OutputPath (Join-Path $WorkDirectory 'forbidden.pptx') -ChangesPath $deletePath -Operation Polish} 'protected' 'Protected title deletion'
    Assert-Rejected {New-BriDeck -MapPath $mapPath -OutputPath $deck} 'exists' 'Existing output overwrite'
    $capacity=$map|ConvertTo-Json -Depth 25|ConvertFrom-Json
    $tableSlide=$capacity.slides|Where-Object {$_.id -eq 'table'}
    $tableSlide.body.columns=@('1','2','3','4','5','6','7')
    $capacityPath=Write-JsonFixture $capacity 'invalid-capacity.json'
    Assert-Rejected {Read-BriMap $capacityPath} 'split/reframe' 'Oversized table'
    $rhythm=$map|ConvertTo-Json -Depth 25|ConvertFrom-Json
    $repeated=@()
    for($repeat=1;$repeat -le 3;$repeat++){$copy=$rhythm.slides[1]|ConvertTo-Json -Depth 20|ConvertFrom-Json;$copy.id="repeat-$repeat";$repeated+=$copy}
    $rhythm.slides=@($rhythm.slides[0])+$repeated
    $rhythmPath=Write-JsonFixture $rhythm 'invalid-rhythm.json'
    Assert-Rejected {Read-BriMap $rhythmPath} 'consecutive' 'Third identical body pattern'
    $dense=$map|ConvertTo-Json -Depth 25|ConvertFrom-Json
    foreach($item in $dense.slides[1..3]){$item.density='dense'}
    $densePath=Write-JsonFixture $dense 'invalid-density.json'
    Assert-Rejected {Read-BriMap $densePath} 'two dense' 'Third dense slide'
    $selector=$map|ConvertTo-Json -Depth 25|ConvertFrom-Json
    $selector.slides[1]|Add-Member -NotePropertyName pattern -NotePropertyValue 'brand_table'
    $selectorPath=Write-JsonFixture $selector 'invalid-selector.json'
    Assert-Rejected {Read-BriMap $selectorPath} 'Intent selects' 'Wrong body pattern'
    Assert-Rejected {ConvertTo-BriColor '123ZZZ'} 'Invalid' 'Invalid color token'
    Assert-Rejected {New-BriDeck -MapPath $mapPath -OutputPath (Join-Path $WorkDirectory 'no-template.pptx') -TemplatePath (Join-Path $WorkDirectory 'missing.potx')} 'does not exist' 'Missing template'
    $missing=$map|ConvertTo-Json -Depth 25|ConvertFrom-Json
    ($missing.slides|Where-Object {$_.id -eq 'photo'}).body.path='missing-image.png'
    $missingPath=Write-JsonFixture $missing 'missing-image.json'
    Assert-Rejected {Read-BriMap $missingPath} 'Photo missing' 'Missing photo'
    $overflow=$faithfulChanges|ConvertTo-Json -Depth 15|ConvertFrom-Json
    $overflow.edits[0].replace=('Long replacement ' * 90)
    $overflowPath=Write-JsonFixture $overflow 'overflow-changes.json'
    Assert-Rejected {Edit-BriDeck -InputPath $deck -OutputPath (Join-Path $WorkDirectory 'overflow.pptx') -ChangesPath $overflowPath -Operation Populate} 'fit' 'Faithful overflowing text'
}
$render=Export-BriDeck $deck (Join-Path $WorkDirectory 'render')
Assert-True ($render.Images -eq $map.slides.Count) 'PowerPoint exported every slide'
$summary=[pscustomobject]@{status='pass';checks=$checks;work_directory=$WorkDirectory;map=$mapPath;deck=$deck;chart_edit=$dataEdit;fit=$fit;render=$render;visual_review='pending'}
$summary|ConvertTo-Json -Depth 20|Set-Content -LiteralPath (Join-Path $WorkDirectory 'native-results.json') -Encoding UTF8
$summary|ConvertTo-Json -Depth 20
