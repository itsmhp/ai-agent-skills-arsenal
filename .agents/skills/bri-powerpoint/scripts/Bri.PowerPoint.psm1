Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:SkillRoot = Split-Path -Parent $PSScriptRoot
$script:Tokens = Get-Content (Join-Path $script:SkillRoot 'assets\bri-design-tokens.json') -Raw -Encoding UTF8 | ConvertFrom-Json

function Get-BriTokens { return $script:Tokens }

function ConvertTo-BriColor {
    param([Parameter(Mandatory)][string]$Hex)
    if ($Hex -notmatch '^[0-9A-Fa-f]{6}$') { throw "Invalid six-digit color: $Hex" }
    return [Convert]::ToInt32($Hex.Substring(0, 2), 16) + ([Convert]::ToInt32($Hex.Substring(2, 2), 16) -shl 8) + ([Convert]::ToInt32($Hex.Substring(4, 2), 16) -shl 16)
}

function ConvertFrom-BriColor {
    param([int]$Color)
    return '{0:X2}{1:X2}{2:X2}' -f ($Color -band 255), (($Color -shr 8) -band 255), (($Color -shr 16) -band 255)
}

function Get-BriField {
    param($Object, [string]$Name, $Default = $null)
    if ($null -ne $Object -and $null -ne $Object.PSObject.Properties[$Name]) { return $Object.$Name }
    return $Default
}

function Test-BriPrerequisites {
    Add-Type -AssemblyName System.Drawing
    $collection = New-Object System.Drawing.Text.InstalledFontCollection
    try { $families = @($collection.Families | ForEach-Object { $_.Name }) }
    finally { $collection.Dispose() }
    $missing = @($script:Tokens.fonts.heading, $script:Tokens.fonts.body | Where-Object { $_ -notin $families })
    $registered = $null -ne [type]::GetTypeFromProgID('PowerPoint.Application')
    $result = [pscustomobject]@{ PowerPointRegistered = $registered; Fonts = $script:Tokens.fonts; MissingFonts = $missing; Ready = ($registered -and $missing.Count -eq 0) }
    if (-not $result.Ready) { throw ('Preflight blocked; install/approve prerequisites explicitly: ' + ($result | ConvertTo-Json -Compress)) }
    return $result
}

function Assert-BriNewOutput {
    param([string]$Path, [string]$InputPath = '')
    $full = [IO.Path]::GetFullPath($Path)
    if ($InputPath -and $full -eq [IO.Path]::GetFullPath($InputPath)) { throw 'Input and output must differ' }
    if (Test-Path -LiteralPath $full) { throw "Output exists; choose a new path: $full" }
    [void][IO.Directory]::CreateDirectory((Split-Path -Parent $full))
    return $full
}

function Invoke-BriPowerPoint {
    param([scriptblock]$Callback)
    $mutex = New-Object Threading.Mutex($false, 'Local\BriPowerPointToolkit')
    $acquired = $false
    $application = $null
    $ownedProcesses = @()
    $messageFilter = $null
    try {
        try { $acquired = $mutex.WaitOne(0) } catch [Threading.AbandonedMutexException] { $acquired = $true }
        if (-not $acquired) { throw 'Another BRI PowerPoint operation is active; serialize native operations' }
        if (-not ('BriPowerPoint.OfficeMessageFilter' -as [type])) {
            Add-Type -Path (Join-Path $PSScriptRoot 'OfficeMessageFilter.cs')
        }
        $messageFilter = [BriPowerPoint.OfficeMessageFilter]::Register()
        $script:SessionTemp = Join-Path ([IO.Path]::GetTempPath()) ('bri-session-' + [guid]::NewGuid().ToString('N'))
        [void][IO.Directory]::CreateDirectory($script:SessionTemp)
        $script:ChartReferences = New-Object 'System.Collections.Generic.List[object]'
        $existingProcessIds=@(Get-Process | Where-Object {$_.ProcessName -eq 'POWERPNT'} | ForEach-Object {$_.Id})
        $application = New-Object -ComObject PowerPoint.Application
        if($existingProcessIds.Count -eq 0){$ownedProcesses=@(Get-Process | Where-Object {$_.ProcessName -eq 'POWERPNT'})}
        & $Callback $application
    }
    finally {
        if ($acquired -and $null -ne (Get-Variable -Name ChartReferences -Scope Script -ErrorAction SilentlyContinue)) {
            for ($referenceIndex = $script:ChartReferences.Count - 1; $referenceIndex -ge 0; $referenceIndex--) {
                try { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($script:ChartReferences[$referenceIndex]) }
                catch { Write-Warning "Owned chart reference cleanup: $($_.Exception.Message)" }
            }
            $script:ChartReferences.Clear()
        }
        if ($null -ne $application) {
            try {
                if ($ownedProcesses.Count -gt 0 -and $application.Presentations.Count -eq 0) {
                    $application.Quit()
                    foreach($process in $ownedProcesses){if(-not $process.WaitForExit(10000)){Write-Warning 'Owned PowerPoint is still exiting; do not start another native session yet'}}
                }
            } catch { Write-Warning "PowerPoint cleanup: $($_.Exception.Message)" }
            [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($application)
        }
        if ($acquired) { $mutex.ReleaseMutex() }
        if ($acquired -and $null -ne (Get-Variable -Name SessionTemp -Scope Script -ErrorAction SilentlyContinue)) {
            Remove-Item -LiteralPath $script:SessionTemp -Recurse -Force -ErrorAction SilentlyContinue
        }
        if ($null -ne $messageFilter) {
            try { $messageFilter.Dispose() } catch { Write-Warning "COM filter restoration: $($_.Exception.Message)" }
        }
        $mutex.Dispose()
    }
}

function Open-BriCopy {
    param($Application, [string]$Path, [switch]$WithWindow)
    $copy = Join-Path $script:SessionTemp ([guid]::NewGuid().ToString('N') + [IO.Path]::GetExtension($Path))
    Copy-Item -LiteralPath $Path -Destination $copy
    return $Application.Presentations.Open($copy, 0, 0, $(if($WithWindow){-1}else{0}))
}

function Close-BriPresentation {
    param($Presentation)
    if ($null -ne $Presentation) {
        try { $Presentation.Saved = -1; $Presentation.Close() } catch { Write-Warning "Owned presentation cleanup: $($_.Exception.Message)" }
        [void][Runtime.InteropServices.Marshal]::FinalReleaseComObject($Presentation)
    }
}

function Set-BriText {
    param($Shape, [string]$Text, [double]$Size, [string]$Color, [switch]$Heading, [int]$Align = 1, [switch]$TableCell)
    if ($Size -notin $script:Tokens.presentation.font_ladder) { throw "Size $Size is outside BRI presentation ladder" }
    $width = $Shape.Width
    $height = $Shape.Height
    $frame = $Shape.TextFrame
    if (-not $TableCell) { $frame.AutoSize = 0; $frame.WordWrap = -1 }
    $frame.MarginLeft = 0
    $frame.MarginRight = 0
    $frame.MarginTop = 0
    $frame.MarginBottom = 0
    $frame.VerticalAnchor = 1
    $range = $frame.TextRange
    $range.Text = $Text
    $range.Font.Name = if ($Heading) { $script:Tokens.fonts.heading } else { $script:Tokens.fonts.body }
    $range.Font.Size = $Size
    $range.Font.Bold = 0
    $range.Font.Color.RGB = ConvertTo-BriColor $Color
    $range.ParagraphFormat.Alignment = $Align
    $range.ParagraphFormat.SpaceBefore = 0
    $range.ParagraphFormat.SpaceAfter = 0
    $range.ParagraphFormat.LineRuleWithin = -1
    $range.ParagraphFormat.SpaceWithin = 1.05
    if (-not $TableCell) {
        $Shape.TextFrame2.AutoSize = 0
        $Shape.Width = $width
        $Shape.Height = $height
    }
}

function Add-BriText {
    param($Slide, [string]$Role, [string]$Text, [double]$X, [double]$Y, [double]$Width, [double]$Height, [double]$Size = 20, [string]$Color = '', [switch]$Heading)
    if (-not $Color) { $Color = $script:Tokens.light.text }
    $shape = $Slide.Shapes.AddTextbox(1, $X, $Y, $Width, $Height)
    $shape.Name = 'bri.' + $Role
    $shape.Tags.Add('BRI_ROLE', $Role)
    $shape.Tags.Add('BRI_TEXT_STYLE', $(if ($Heading) { 'heading' } else { 'body' }))
    Set-BriText $shape $Text $Size $Color -Heading:$Heading
    return $shape
}

function Set-BriNotes {
    param($Slide, [string]$Text)
    foreach ($placeholder in @($Slide.NotesPage.Shapes.Placeholders)) {
        if ($placeholder.PlaceholderFormat.Type -eq 2) { $placeholder.TextFrame.TextRange.Text = $Text; return }
    }
    throw "No notes body on slide $($Slide.SlideID)"
}

function New-BriTemplate {
    param([string]$OutputPath, [string]$LogoPath)
    [void](Test-BriPrerequisites)
    if (-not (Test-Path -LiteralPath $LogoPath)) { throw "Missing source-traceable logo: $LogoPath" }
    $output = Assert-BriNewOutput $OutputPath
    Invoke-BriPowerPoint {
        param($application)
        $presentation = $null
        try {
            $presentation = $application.Presentations.Add(0)
            $presentation.PageSetup.SlideWidth = $script:Tokens.presentation.width_pt
            $presentation.PageSetup.SlideHeight = $script:Tokens.presentation.height_pt
            $master = $presentation.SlideMaster
            for ($index = $master.Shapes.Count; $index -ge 1; $index--) { $master.Shapes.Item($index).Delete() }
            $master.Theme.ThemeFontScheme.MajorFont(1).Name = $script:Tokens.fonts.heading
            $master.Theme.ThemeFontScheme.MinorFont(1).Name = $script:Tokens.fonts.body
            $layoutNames = @()
            foreach ($kind in @('cover', 'section', 'content', 'closing')) {
                $layout = $master.CustomLayouts.Add($master.CustomLayouts.Count + 1)
                $layout.Name = $script:Tokens.presentation.layouts.$kind
                $layoutNames += $layout.Name
                for ($index = $layout.Shapes.Count; $index -ge 1; $index--) { $layout.Shapes.Item($index).Delete() }
                $mode = if ($kind -eq 'content') { 'light' } else { 'dark' }
                $palette = $script:Tokens.$mode
                $layout.FollowMasterBackground = 0
                $layout.Background.Fill.Solid()
                $layout.Background.Fill.ForeColor.RGB = ConvertTo-BriColor $palette.background
                $titleY = if ($kind -eq 'content') { 54 } else { 132 }
                $titleH = if ($kind -eq 'content') { 96 } else { 164 }
                $titleSize = if ($kind -eq 'content') { 40 } else { 66 }
                $title = $layout.Shapes.AddPlaceholder(1, 48, $titleY, 792, $titleH)
                $title.Name = 'bri.title'
                Set-BriText $title 'Judul' $titleSize $palette.text -Heading
                if ($kind -ne 'content') {
                    $subtitle = $layout.Shapes.AddPlaceholder(4, 48, 320, 808, 80)
                    $subtitle.Name = 'bri.subtitle'
                    Set-BriText $subtitle 'Konteks presentasi' 24 $palette.secondary
                }
                $date = $layout.Shapes.AddPlaceholder(16, 48, 492, 220, 20)
                $date.Name = 'bri.date'
                Set-BriText $date 'Tanggal' 12 $palette.secondary
                $footer = $layout.Shapes.AddPlaceholder(15, 274, 492, 532, 20)
                $footer.Name = 'bri.classification'
                Set-BriText $footer 'Klasifikasi' 12 $palette.secondary
                $number = $layout.Shapes.AddPlaceholder(13, 852, 492, 60, 20)
                $number.Name = 'bri.slide_number'
                Set-BriText $number '1' 12 $palette.secondary -Align 3
                if ($mode -eq 'light') {
                    $backing = $layout.Shapes.AddShape(1, 864, 44, 48, 48)
                    $backing.Name = 'bri.logo_backing'
                    $backing.Fill.Solid()
                    $backing.Fill.ForeColor.RGB = ConvertTo-BriColor $script:Tokens.brand.blue
                    $backing.Line.Visible = 0
                }
                $logo = $layout.Shapes.AddPicture([IO.Path]::GetFullPath($LogoPath), 0, -1, 868, 48, 40, 40)
                $logo.Name = 'bri.logo'
                $logo.AlternativeText = 'BRI'
                $layout.HeadersFooters.Footer.Visible = -1
                $layout.HeadersFooters.DateAndTime.Visible = -1
                $layout.HeadersFooters.SlideNumber.Visible = -1
                $layout.HeadersFooters.DateAndTime.UseFormat = 0
                $sample = $presentation.Slides.AddSlide($presentation.Slides.Count + 1, $layout)
                $sample.Tags.Add('BRI_ROLE', $kind)
                $sample.Tags.Add('BRI_MODE', $mode)
                Set-BriNotes $sample 'Template internal berbasis BRI DS v5. Bukan template korporat resmi.'
            }
            for ($index = $master.CustomLayouts.Count; $index -ge 1; $index--) {
                if ($master.CustomLayouts.Item($index).Name -notin $layoutNames) { $master.CustomLayouts.Item($index).Delete() }
            }
            $presentation.Tags.Add('BRI_TEMPLATE', 'INTERNAL_DS_V5')
            $presentation.SaveAs($output, 26)
        }
        finally { Close-BriPresentation $presentation }
    }
    return [pscustomobject]@{Output = $output; Kind = 'Internal starter'; Layouts = $script:Tokens.presentation.layouts}
}

function Get-BriInspection {
    param([string]$InputPath)
    $resolvedInput = (Resolve-Path -LiteralPath $InputPath).Path
    Invoke-BriPowerPoint {
        param($application)
        $presentation = $null
        try {
            $presentation = Open-BriCopy $application $resolvedInput
            $layouts = @()
            foreach ($design in @($presentation.Designs)) {
                foreach ($layout in @($design.SlideMaster.CustomLayouts)) {
                    $shapes = @()
                    foreach ($shape in @($layout.Shapes)) {
                        $type = if ($shape.Type -eq 14) { $shape.PlaceholderFormat.Type } else { 0 }
                        $shapes += [pscustomobject]@{Name=$shape.Name; Id=$shape.Id; PlaceholderType=$type; X=$shape.Left; Y=$shape.Top; W=$shape.Width; H=$shape.Height}
                    }
                    $layouts += [pscustomobject]@{Design=$design.Name; Name=$layout.Name; Shapes=$shapes}
                }
            }
            $slides = @()
            foreach ($slide in @($presentation.Slides)) {
                $shapes = @()
                foreach ($shape in @($slide.Shapes)) {
                    $text = if ($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1) { $shape.TextFrame.TextRange.Text } else { '' }
                    $type = if ($shape.Type -eq 14) { $shape.PlaceholderFormat.Type } else { 0 }
                    $shapes += [pscustomobject]@{Id=$shape.Id; Name=$shape.Name; PlaceholderType=$type; Text=$text; X=$shape.Left; Y=$shape.Top; W=$shape.Width; H=$shape.Height; HasChart=($shape.HasChart -eq -1); HasTable=($shape.HasTable -eq -1)}
                }
                $slides += [pscustomobject]@{Index=$slide.SlideIndex; Id=$slide.SlideID; Layout=$slide.CustomLayout.Name; Shapes=$shapes}
            }
            return [pscustomobject]@{Input=$resolvedInput; PowerPoint=$application.Version; Width=$presentation.PageSetup.SlideWidth; Height=$presentation.PageSetup.SlideHeight; Layouts=$layouts; Slides=$slides}
        }
        finally { Close-BriPresentation $presentation }
    }
}

function Get-BriPattern {
    param([string]$Intent)
    $intents = @('table', 'trend', 'ranking', 'composition', 'metrics', 'process', 'relationships', 'sides', 'evidence', 'takeaway', 'ideas')
    for ($index = 0; $index -lt $intents.Count; $index++) {
        if ($Intent -eq $intents[$index]) { return $script:Tokens.pattern_order[$index] }
    }
    throw "Unknown primary intent '$Intent'; reframe, do not default to cards"
}

function Assert-BriItems {
    param($Items, [int]$Minimum, [int]$Maximum, [string]$Label)
    if ($null -eq $Items -or @($Items).Count -lt $Minimum -or @($Items).Count -gt $Maximum) {
        throw "$Label requires $Minimum..$Maximum items; split/reframe the slide"
    }
}

function Assert-BriTextValue {
    param($Value, [string]$Label)
    if ($Value -isnot [string] -or [string]::IsNullOrWhiteSpace($Value)) { throw "Missing text: $Label" }
}

function Read-BriMap {
    param([string]$Path)
    $resolved = (Resolve-Path -LiteralPath $Path).Path
    $map = Get-Content -LiteralPath $resolved -Raw -Encoding UTF8 | ConvertFrom-Json
    if ($map.mode -ne 'brand-safe-rich') { throw 'Seed requires mode brand-safe-rich' }
    Assert-BriTextValue $map.date 'explicit date or labeled draft date'
    Assert-BriTextValue $map.classification 'classification'
    Assert-BriItems $map.slides 1 100 'Deck'
    $identities = @{}
    $previousPattern = ''
    $repetitions = 0
    $denseCount = 0
    foreach ($slide in $map.slides) {
        Assert-BriTextValue $slide.id 'slide id'
        if ($identities.ContainsKey($slide.id)) { throw "Duplicate slide id $($slide.id)" }
        $identities[$slide.id] = $true
        if ($slide.role -notin @('cover', 'section', 'content', 'closing')) { throw "Invalid slide role $($slide.role)" }
        Assert-BriTextValue $slide.title 'title'
        Assert-BriTextValue $slide.notes 'notes'
        if ($slide.role -ne 'content') {
            Assert-BriTextValue $slide.subtitle 'subtitle'
            $denseCount = 0; $repetitions = 0; $previousPattern = ''
            continue
        }
        Assert-BriTextValue $slide.source_note 'source_note'
        Assert-BriTextValue $slide.visual_intent 'visual_intent'
        if ($slide.density -notin @('sparse', 'normal', 'dense')) { throw 'density must be sparse, normal, or dense' }
        $denseCount = if ($slide.density -eq 'dense') { $denseCount + 1 } else { 0 }
        if ($denseCount -gt 2) { throw 'After two dense slides add a meaningful non-dense beat' }
        $pattern = Get-BriPattern $slide.intent
        $declared = Get-BriField $slide 'pattern' $pattern
        if ($declared -ne $pattern) { throw "Intent selects $pattern, not $declared" }
        $repetitions = if ($pattern -eq $previousPattern) { $repetitions + 1 } else { 1 }
        if ($repetitions -gt 2) { throw "More than two consecutive $pattern patterns; reorder or add a meaningful synthesis" }
        $previousPattern = $pattern
        $body = $slide.body
        switch ($pattern) {
            'brand_table' {
                Assert-BriItems $body.columns 1 6 'Table columns'; Assert-BriItems $body.rows 1 8 'Table rows'
                foreach ($row in $body.rows) { if (@($row).Count -ne @($body.columns).Count) { throw 'Ragged table row' } }
            }
            { $_ -in @('native_line', 'native_bar', 'native_stack') } {
                $limit = if ($pattern -eq 'native_line') { 12 } else { 8 }
                $seriesLimit = if ($pattern -eq 'native_stack') { 5 } else { 3 }
                Assert-BriItems $body.categories 1 $limit 'Chart categories'; Assert-BriItems $body.series 1 $seriesLimit 'Chart series'
                foreach ($category in $body.categories) { Assert-BriTextValue $category 'category' }
                foreach ($series in $body.series) {
                    Assert-BriTextValue $series.name 'series name'
                    if (@($series.values).Count -ne @($body.categories).Count) { throw 'Chart values must match categories' }
                    foreach ($value in $series.values) {
                        if ($null -eq $value -or $value -is [string] -or $value -is [bool] -or [double]::IsNaN([double]$value) -or [double]::IsInfinity([double]$value)) { throw 'Chart data must be finite numeric values' }
                        if ($pattern -eq 'native_stack' -and $value -lt 0) { throw 'Stack values cannot be negative' }
                    }
                }
                if ($pattern -eq 'native_stack') {
                    Assert-BriTextValue $body.total_meaning 'stack total_meaning'
                    for ($index=0; $index -lt $body.categories.Count; $index++) {
                        $total=0.0; foreach ($series in $body.series) { $total += $series.values[$index] }
                        if ($total -le 0) { throw 'Each composition total must be positive' }
                    }
                }
            }
            'stat_row' { Assert-BriItems $body.items 1 3 'Metrics'; foreach ($item in $body.items) { Assert-BriTextValue $item.value 'value with units'; Assert-BriTextValue $item.label 'label'; Assert-BriTextValue $item.detail 'metric evidence' } }
            'process_flow' { Assert-BriItems $body.steps 3 6 'Process steps'; foreach ($step in $body.steps) { Assert-BriTextValue $step.title 'step title'; Assert-BriTextValue $step.detail 'step detail' } }
            'architecture' {
                Assert-BriItems $body.nodes 1 8 'Architecture nodes'
                $nodes=@{}
                foreach ($node in $body.nodes) {
                    Assert-BriTextValue $node.id 'node id'; Assert-BriTextValue $node.label 'node label'
                    if ($nodes.ContainsKey($node.id)) { throw 'Duplicate architecture node' }; $nodes[$node.id]=$true
                    if ($node.x -lt 0 -or $node.y -lt 0 -or $node.w -le 0 -or $node.h -le 0 -or $node.x+$node.w -gt 864 -or $node.y+$node.h -gt 280) { throw 'Architecture node is outside body bounds' }
                }
                foreach ($edge in $body.edges) { if (-not $nodes.ContainsKey($edge.from) -or -not $nodes.ContainsKey($edge.to)) { throw 'Unknown architecture edge endpoint' } }
            }
            'comparison_spread' { Assert-BriItems $body.sides 2 2 'Comparison sides'; foreach ($side in $body.sides) { Assert-BriTextValue $side.title 'side title'; Assert-BriItems $side.points 1 3 'Comparison points'; foreach ($point in $side.points) { Assert-BriTextValue $point 'comparison point' } } }
            'photo_evidence' {
                Assert-BriTextValue $body.alt 'photo alt'; Assert-BriTextValue $body.provenance 'photo provenance'; Assert-BriTextValue $body.caption 'photo caption'
                $photoPath = $body.path
                if (-not [IO.Path]::IsPathRooted($photoPath)) { $photoPath=Join-Path (Split-Path -Parent $resolved) $photoPath }
                if (-not (Test-Path -LiteralPath $photoPath -PathType Leaf)) { throw "Photo missing: $photoPath" }
                $body.path = [IO.Path]::GetFullPath($photoPath)
            }
            'statement' { Assert-BriTextValue $body.text 'statement'; Assert-BriTextValue $body.detail 'statement detail' }
            'editorial_columns' { Assert-BriItems $body.items 2 3 'Editorial columns'; foreach ($item in $body.items) { Assert-BriTextValue $item.title 'column title'; Assert-BriTextValue $item.text 'column text' } }
        }
    }
    return $map
}

function Add-BriRect {
    param($Slide, [string]$Role, [double]$X, [double]$Y, [double]$W, [double]$H, [string]$Fill)
    $shape=$Slide.Shapes.AddShape(1,$X,$Y,$W,$H)
    $shape.Name='bri.'+$Role; $shape.Tags.Add('BRI_ROLE',$Role)
    $shape.Fill.Solid(); $shape.Fill.ForeColor.RGB=ConvertTo-BriColor $Fill; $shape.Line.Visible=0
    return $shape
}

function Add-BriLine {
    param($Slide, [double]$X1,[double]$Y1,[double]$X2,[double]$Y2,[string]$Color,[switch]$Arrow)
    $shape=$Slide.Shapes.AddLine($X1,$Y1,$X2,$Y2)
    $shape.Name='bri.body.connector.'+$shape.Id
    $shape.Line.ForeColor.RGB=ConvertTo-BriColor $Color; $shape.Line.Weight=2
    if ($Arrow) { $shape.Line.EndArrowheadStyle=3 }
}

function Set-BriPlaceholder {
    param($Slide, [int]$Type, [string]$Role, [string]$Text, [double]$Size, [string]$Color, [switch]$Heading)
    $candidates=@($Slide.Shapes | Where-Object { $_.Type -eq 14 -and $_.PlaceholderFormat.Type -eq $Type })
    if ($candidates.Count -eq 0) {
        $native=@($Slide.CustomLayout.Shapes | Where-Object { $_.Type -eq 14 -and $_.PlaceholderFormat.Type -eq $Type })
        if ($native.Count -ne 1) { throw "Missing/ambiguous native layout role $Role" }
        $reference=$native[0]
        $candidates=@($Slide.Shapes.AddPlaceholder($Type,$reference.Left,$reference.Top,$reference.Width,$reference.Height))
    }
    if ($candidates.Count -ne 1) { throw "Ambiguous/missing $Role placeholder on slide $($Slide.SlideID); inspect the supplied layout" }
    $shape=$candidates[0]
    $shape.Name='bri.'+$Role
    $shape.Tags.Add('BRI_ROLE',$Role)
    $shape.Tags.Add('BRI_PROTECTED','TRUE')
    $align=if ($Role -eq 'slide_number') { 3 } else { 1 }
    Set-BriText $shape $Text $Size $Color -Heading:$Heading -Align $align
}

function Add-BriBody {
    param($Slide, $Spec)
    $body=$Spec.body
    $pattern=Get-BriPattern $Spec.intent
    $palette=$script:Tokens.light
    $Slide.Tags.Add('BRI_PATTERN',$pattern)
    $Slide.Tags.Add('BRI_DENSITY',$Spec.density)
    $fontSize=if ((Get-BriField $Spec 'reference' $false) -or $pattern -in @('brand_table','native_line','native_bar','native_stack')) { 16 } else { 20 }
    switch ($pattern) {
        'brand_table' {
            $shape=$Slide.Shapes.AddTable($body.rows.Count+1,$body.columns.Count,48,170,864,280)
            $shape.Name='bri.body.table'; $shape.AlternativeText=$Spec.visual_intent
            $table=$shape.Table; $table.FirstRow=-1
            for ($rowIndex=1; $rowIndex -le $body.rows.Count+1; $rowIndex++) {
                for ($colIndex=1; $colIndex -le $body.columns.Count; $colIndex++) {
                    $cell=$table.Cell($rowIndex,$colIndex).Shape
                    $value=if ($rowIndex -eq 1) { $body.columns[$colIndex-1] } else { [string]$body.rows[$rowIndex-2][$colIndex-1] }
                    $cell.Fill.Visible=0
                    Set-BriText $cell ([string]$value) 16 $(if($rowIndex -eq 1){$palette.accent}else{$palette.text}) -Heading:($rowIndex -eq 1) -TableCell
                    for ($borderIndex=1; $borderIndex -le 6; $borderIndex++) { $table.Cell($rowIndex,$colIndex).Borders.Item($borderIndex).Visible=0 }
                    $bottom=$table.Cell($rowIndex,$colIndex).Borders.Item(3); $bottom.Visible=-1; $bottom.ForeColor.RGB=ConvertTo-BriColor $palette.border; $bottom.Weight=0.75
                }
            }
        }
        'process_flow' {
            $count=$body.steps.Count; $gap=24; $width=(864-($count-1)*$gap)/$count
            for ($index=0; $index -lt $count; $index++) {
                $left=48+$index*($width+$gap)
                [void](Add-BriRect $Slide "body.step.$index" $left 196 $width 58 $palette.surface)
                [void](Add-BriText $Slide "body.step_title.$index" $body.steps[$index].title ($left+8) 207 ($width-16) 44 $fontSize $palette.accent -Heading)
                [void](Add-BriText $Slide "body.step_detail.$index" $body.steps[$index].detail $left 285 $width 146 $fontSize $palette.text)
                if($index -lt $count-1){Add-BriLine $Slide ($left+$width+3) 225 ($left+$width+$gap-3) 225 $palette.accent -Arrow}
            }
        }
        'statement' {
            [void](Add-BriText $Slide 'body.statement' $body.text 48 187 824 128 40 $palette.accent -Heading)
            [void](Add-BriText $Slide 'body.detail' $body.detail 48 342 792 100 20 $palette.secondary)
        }
        'stat_row' {
            $width=864/$body.items.Count
            for($index=0;$index -lt $body.items.Count;$index++){
                $left=48+$index*$width
                [void](Add-BriText $Slide "body.value.$index" $body.items[$index].value $left 183 ($width-28) 68 40 $palette.accent -Heading)
                [void](Add-BriText $Slide "body.label.$index" $body.items[$index].label $left 281 ($width-28) 60 20 $palette.text -Heading)
                [void](Add-BriText $Slide "body.detail.$index" $body.items[$index].detail $left 358 ($width-28) 84 20 $palette.secondary)
            }
        }
        'architecture' {
            $nodes=@{}; foreach($node in $body.nodes){$nodes[$node.id]=$node}
            foreach($edge in $body.edges){
                $from=$nodes[$edge.from];$to=$nodes[$edge.to]
                Add-BriLine $Slide (48+$from.x+$from.w) (170+$from.y+$from.h/2) (48+$to.x) (170+$to.y+$to.h/2) $palette.accent -Arrow
            }
            foreach($node in $body.nodes){
                [void](Add-BriRect $Slide ("body.node."+$node.id) (48+$node.x) (170+$node.y) $node.w $node.h $palette.accent)
                [void](Add-BriText $Slide ("body.node_label."+$node.id) $node.label (60+$node.x) (182+$node.y) ($node.w-24) ($node.h-24) $fontSize 'FFFFFF' -Heading)
            }
        }
        'comparison_spread' {
            for($index=0;$index -lt 2;$index++){
                $left=48+$index*456; $side=$body.sides[$index]
                [void](Add-BriText $Slide "body.side.$index" $side.title $left 174 408 49 $fontSize $palette.accent -Heading)
                for($point=0;$point -lt $side.points.Count;$point++){
                    [void](Add-BriText $Slide "body.point.$index.$point" $side.points[$point] $left (238+$point*70) 400 61 $fontSize $palette.text)
                }
            }
        }
        'editorial_columns' {
            $width=864/$body.items.Count
            for($index=0;$index -lt $body.items.Count;$index++){
                $left=48+$index*$width;$item=$body.items[$index]
                [void](Add-BriText $Slide "body.column_title.$index" $item.title $left 177 ($width-28) 63 $fontSize $palette.accent -Heading)
                [void](Add-BriText $Slide "body.column_text.$index" $item.text $left 261 ($width-28) 180 $fontSize $palette.text)
            }
        }
        'photo_evidence' {
            $photo=$Slide.Shapes.AddPicture($body.path,0,-1,48,170,-1,-1)
            $originalWidth=[double]$photo.Width
            $originalHeight=[double]$photo.Height
            $scale=[Math]::Min(590.0/$originalWidth,280.0/$originalHeight)
            $photo.LockAspectRatio=0
            $photo.Width=[single]($originalWidth*$scale)
            $photo.Height=[single]($originalHeight*$scale)
            $photo.LockAspectRatio=-1
            $photo.Name='bri.body.photo';$photo.AlternativeText=$body.alt
            [void](Add-BriText $Slide 'body.caption' $body.caption 674 180 238 260 $fontSize $palette.text)
        }
        { $_ -in @('native_line','native_bar','native_stack') } { Add-BriChart $Slide $Spec $pattern | Out-Null }
        default { throw "Pattern $pattern is not yet implemented" }
    }
    [void](Add-BriText $Slide 'source_note' $Spec.source_note 48 462 864 22 12 $palette.secondary)
}

function Register-BriChartReference {
    param($Reference)
    if($null -eq $Reference){throw 'Office returned a null native chart object'}
    $script:ChartReferences.Add($Reference)
    return ,$Reference
}

function Add-BriChart {
    param($Slide,$Spec,[string]$Pattern)
    $body=$Spec.body
    $type=switch($Pattern){'native_line'{4};'native_bar'{57};'native_stack'{58}}
    $shapes=Register-BriChartReference ($Slide.Shapes)
    $shape=Register-BriChartReference ($shapes.AddChart2(-1,$type,48,170,864,280,[bool]$false))
    $shape.Name='bri.body.chart';$shape.AlternativeText=$Spec.visual_intent
    $tags=Register-BriChartReference ($shape.Tags)
    $tags.Add('BRI_ROLE','body.chart')
    $chart=Register-BriChartReference ($shape.Chart)
    $chartData=Register-BriChartReference ($chart.ChartData)
    $workbook=$null
    $stage='activate embedded workbook'
    try {
        $chartData.Activate()
        $stage='acquire embedded workbook'
        $workbook=Register-BriChartReference ($chartData.Workbook)
        [void](Register-BriChartReference ($workbook.Application))
        $stage='acquire embedded worksheets'
        $worksheets=Register-BriChartReference ($workbook.Worksheets)
        $stage='acquire embedded worksheet'
        $sheet=Register-BriChartReference ($worksheets.Item(1))
        $stage='acquire embedded cells'
        $cells=Register-BriChartReference ($sheet.Cells)
        $stage='populate embedded worksheet'
        [void]$cells.Clear()
        $cell=Register-BriChartReference ($cells.Item(1,1))
        $cell.Value2='Category'
        for($row=0;$row -lt $body.categories.Count;$row++){
            $cell=Register-BriChartReference ($cells.Item($row+2,1))
            $cell.Value2=[string]$body.categories[$row]
        }
        for($seriesIndex=0;$seriesIndex -lt $body.series.Count;$seriesIndex++){
            $series=$body.series[$seriesIndex]
            $cell=Register-BriChartReference ($cells.Item(1,$seriesIndex+2))
            $cell.Value2=[string]$series.name
            for($row=0;$row -lt $series.values.Count;$row++){
                $cell=Register-BriChartReference ($cells.Item($row+2,$seriesIndex+2))
                $cell.Value2=[double]$series.values[$row]
            }
        }
        $lastColumn=[char]([int][char]'A'+$body.series.Count)
        $address="='$($sheet.Name)'!`$A`$1:`$$lastColumn`$$($body.categories.Count+1)"
        $stage='set chart source data'
        $chart.SetSourceData($address,2)
        $stage='format chart area'
        $chart.HasTitle=0
        $chart.HasLegend=($body.series.Count -gt 1)
        $chartArea=Register-BriChartReference ($chart.ChartArea)
        $chartFont=Register-BriChartReference ($chartArea.Font)
        $chartFont.Name=$script:Tokens.fonts.body
        $chartFont.Size=16
        $chartFont.Color=ConvertTo-BriColor $script:Tokens.light.secondary
        $plotArea=Register-BriChartReference ($chart.PlotArea)
        foreach($area in @($chartArea,$plotArea)){
            $areaFormat=Register-BriChartReference ($area.Format)
            $areaFill=Register-BriChartReference ($areaFormat.Fill)
            $areaLine=Register-BriChartReference ($areaFormat.Line)
            $areaFill.Visible=0
            $areaLine.Visible=0
        }
        $stage='format chart axes'
        foreach($axisType in @(1,2)){
            $axis=Register-BriChartReference ($chart.Axes($axisType))
            $tickLabels=Register-BriChartReference ($axis.TickLabels)
            $tickFont=Register-BriChartReference ($tickLabels.Font)
            $tickFont.Name=$script:Tokens.fonts.body
            $tickFont.Size=16
            $tickFont.Color=ConvertTo-BriColor $script:Tokens.light.secondary
            $axisFormat=Register-BriChartReference ($axis.Format)
            $axisLine=Register-BriChartReference ($axisFormat.Line)
            $axisColor=Register-BriChartReference ($axisLine.ForeColor)
            $axisColor.RGB=ConvertTo-BriColor $script:Tokens.light.border
        }
        $valueAxis=Register-BriChartReference ($chart.Axes(2))
        if($Pattern -ne 'native_line'){$valueAxis.MinimumScale=0}
        $valueAxis.HasMajorGridlines=-1
        $gridlines=Register-BriChartReference ($valueAxis.MajorGridlines)
        $gridFormat=Register-BriChartReference ($gridlines.Format)
        $gridLine=Register-BriChartReference ($gridFormat.Line)
        $gridColor=Register-BriChartReference ($gridLine.ForeColor)
        $gridColor.RGB=ConvertTo-BriColor $script:Tokens.light.border
        if($body.series.Count -gt 1){
            $legend=Register-BriChartReference ($chart.Legend)
            $legend.Position=-4107
            $legendFont=Register-BriChartReference ($legend.Font)
            $legendFont.Name=$script:Tokens.fonts.body
            $legendFont.Size=16
        }
        $stage='format chart series'
        $chartSeries=Register-BriChartReference ($chart.SeriesCollection())
        for($index=1;$index -le $chartSeries.Count;$index++){
            $series=Register-BriChartReference ($chartSeries.Item($index))
            $seriesFormat=Register-BriChartReference ($series.Format)
            $seriesFill=Register-BriChartReference ($seriesFormat.Fill)
            $seriesFillColor=Register-BriChartReference ($seriesFill.ForeColor)
            $seriesLine=Register-BriChartReference ($seriesFormat.Line)
            $seriesLineColor=Register-BriChartReference ($seriesLine.ForeColor)
            $seriesFillColor.RGB=ConvertTo-BriColor $script:Tokens.charts.light[$index-1]
            $seriesLineColor.RGB=ConvertTo-BriColor $script:Tokens.charts.light[$index-1]
            if($Pattern -eq 'native_line'){$seriesLine.Weight=2.5;$series.MarkerStyle=8;$series.MarkerSize=6}
            else {
                $series.ApplyDataLabels()
                $labels=Register-BriChartReference ($series.DataLabels())
                $labelFont=Register-BriChartReference ($labels.Font)
                $labelFont.Name=$script:Tokens.fonts.body
                $labelFont.Size=16
                $labelFont.Color=ConvertTo-BriColor $(if($Pattern -eq 'native_stack'){'FFFFFF'}else{$script:Tokens.light.text})
                $labels.Position=$(if($Pattern -eq 'native_stack'){-4108}else{2})
            }
        }
        $stage='refresh chart'
        $chart.Refresh()
        $stage='close embedded workbook'
        $workbook.Close($true)
        $workbook=$null
    }
    catch {throw [InvalidOperationException]::new("Native chart '$Pattern' failed during ${stage}: $($_.Exception.Message)",$_.Exception)}
    finally {
        if($null -ne $workbook){
            try {$workbook.Close($false)} catch {Write-Warning "Owned chart workbook cleanup: $($_.Exception.Message)"}
        }
    }
}

function Get-BriFitReport {
    param($Presentation)
    $errors=@();$manual=@();$notes=0
    foreach($slide in @($Presentation.Slides)){
        foreach($placeholder in @($slide.NotesPage.Shapes.Placeholders)){
            if($placeholder.PlaceholderFormat.Type -eq 2 -and $placeholder.TextFrame.TextRange.Text.Trim()){$notes++}
        }
        $textShapes=@()
        foreach($shape in @($slide.Shapes)){
            if($shape.HasTable -eq -1){
                for($row=1;$row -le $shape.Table.Rows.Count;$row++){
                    for($column=1;$column -le $shape.Table.Columns.Count;$column++){$textShapes+= [pscustomobject]@{Shape=$shape.Table.Cell($row,$column).Shape;Id="$($shape.Id):${row}:$column";Rotation=0;Local=$true}}
                }
            }
            elseif($shape.HasChart -eq -1 -or $shape.Type -eq 6){$manual+=@{slide=$slide.SlideID;shape=$shape.Id;reason='Chart/group reading order, labels, and geometry need render review'}}
            elseif($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1){$textShapes+=[pscustomobject]@{Shape=$shape;Id=$shape.Id;Rotation=$shape.Rotation;Local=$false}}
        }
        $bounds=@()
        foreach($entry in $textShapes){
            $shape=$entry.Shape
            $range=$shape.TextFrame.TextRange
            $availableWidth=$shape.Width-$shape.TextFrame.MarginLeft-$shape.TextFrame.MarginRight
            $availableHeight=$shape.Height-$shape.TextFrame.MarginTop-$shape.TextFrame.MarginBottom
            $textLeft=if($entry.Local){$shape.Left+$shape.TextFrame.MarginLeft}else{$range.BoundLeft}
            $textTop=if($entry.Local){$shape.Top+$shape.TextFrame.MarginTop}else{$range.BoundTop}
            if($entry.Local -and $range.ParagraphFormat.Alignment -ne 1){$manual+=@{slide=$slide.SlideID;shape=$entry.Id;reason='Non-left table alignment requires render review'}}
            if($range.BoundHeight -gt $availableHeight+1.5 -or $range.BoundWidth -gt $availableWidth+1.5){$errors+=@{slide=$slide.SlideID;shape=$entry.Id;code='TEXT_OVERFLOW';text=$range.Text}}
            if($textLeft -lt -1 -or $textTop -lt -1 -or $textLeft+$range.BoundWidth -gt $Presentation.PageSetup.SlideWidth+1 -or $textTop+$range.BoundHeight -gt $Presentation.PageSetup.SlideHeight+1){$errors+=@{slide=$slide.SlideID;shape=$entry.Id;code='TEXT_OFF_CANVAS';text=$range.Text}}
            if($entry.Rotation -ne 0){$manual+=@{slide=$slide.SlideID;shape=$entry.Id;reason='Rotated text requires visual check'};continue}
            $bounds+=[pscustomobject]@{Id=$entry.Id;Text=$range.Text;Left=$textLeft;Top=$textTop;Right=$textLeft+$range.BoundWidth;Bottom=$textTop+$range.BoundHeight}
        }
        for($first=0;$first -lt $bounds.Count;$first++){
            for($second=$first+1;$second -lt $bounds.Count;$second++){
                $left=$bounds[$first];$right=$bounds[$second]
                if([Math]::Min($left.Right,$right.Right)-[Math]::Max($left.Left,$right.Left) -gt 2 -and [Math]::Min($left.Bottom,$right.Bottom)-[Math]::Max($left.Top,$right.Top) -gt 2){$errors+=@{slide=$slide.SlideID;shape=$left.Id;other=$right.Id;code='TEXT_INTERSECTION'}}
            }
        }
    }
    return [pscustomobject]@{status=$(if($errors.Count){'fail'}elseif($manual.Count){'manual_review'}else{'pass'});slides=$Presentation.Slides.Count;notes=$notes;errors=$errors;manual_review=$manual}
}

function New-BriDeck {
    param([string]$MapPath,[string]$OutputPath,[string]$TemplatePath='')
    [void](Test-BriPrerequisites)
    $map=Read-BriMap $MapPath
    if(-not $TemplatePath){$TemplatePath=Join-Path $script:SkillRoot 'assets\BRI_Internal_DS_v5.potx'}
    $template=(Resolve-Path -LiteralPath $TemplatePath).Path
    $output=Assert-BriNewOutput $OutputPath $template
    Invoke-BriPowerPoint {
        param($application)
        $presentation=$null
        $slideIndex=0
        $specId=''
        $pattern=''
        $stage='create presentation'
        $nativeProcesses=@(Get-Process | Where-Object {$_.ProcessName -in @('POWERPNT','EXCEL')} | ForEach-Object {[pscustomobject]@{Id=$_.Id;Name=$_.ProcessName;Version=$_.FileVersion;StartTime=$_.StartTime}})
        $nativeParents=New-Object 'System.Collections.Generic.List[object]'
        try {
            $hasCharts=@($map.slides | Where-Object { (Get-BriField $_ 'intent') -in @('trend','ranking','composition') }).Count -gt 0
            $presentations=$application.Presentations
            $nativeParents.Add($presentations)
            $presentation=$presentations.Add($(if($hasCharts){-1}else{0}))
            $nativeParents.Add($presentation)
            $stage='apply template'
            $presentation.ApplyTemplate($template)
            $slides=$presentation.Slides
            $nativeParents.Add($slides)
            if($slides.Count -ne 0){throw 'Applying template unexpectedly inserted slides; inspect instead of deleting blindly'}
            $presentation.PageSetup.SlideWidth=960;$presentation.PageSetup.SlideHeight=540
            $designs=$presentation.Designs
            $nativeParents.Add($designs)
            $layoutCatalog=New-Object 'System.Collections.Generic.List[object]'
            foreach($design in @($designs)){
                $nativeParents.Add($design)
                $master=$design.SlideMaster
                $nativeParents.Add($master)
                $master.HeadersFooters.DisplayOnTitleSlide=-1
                $customLayouts=$master.CustomLayouts
                $nativeParents.Add($customLayouts)
                foreach($layout in @($customLayouts)){$nativeParents.Add($layout);$layoutCatalog.Add($layout)}
            }
            foreach($spec in $map.slides){
                $slideIndex++
                $specId=$spec.id
                $pattern=if($spec.role -eq 'content'){Get-BriPattern $spec.intent}else{$spec.role}
                $stage='resolve custom layout'
                $layoutName=Get-BriField $spec 'layout' $script:Tokens.presentation.layouts.($spec.role)
                $layouts=@($layoutCatalog | Where-Object {$_.Name -eq $layoutName})
                if($layouts.Count -ne 1){throw "Layout '$layoutName' missing or ambiguous; inspect template"}
                $stage='add slide'
                $slide=$slides.AddSlide($slides.Count+1,$layouts[0])
                $nativeParents.Add($slide)
                $nativeParents.Add($slide.Shapes)
                $nativeParents.Add($slide.CustomLayout)
                $mode=if($spec.role -eq 'content'){'light'}else{'dark'};$palette=$script:Tokens.$mode
                $slide.Tags.Add('BRI_ROLE',$spec.role);$slide.Tags.Add('BRI_MODE',$mode);$slide.Tags.Add('BRI_ID',$spec.id)
                $slide.FollowMasterBackground=-1
                $titleSize=if($spec.role -eq 'content'){40}else{66}
                $stage='set title placeholder'
                Set-BriPlaceholder $slide 1 'title' $spec.title $titleSize $palette.text -Heading
                if($spec.role -ne 'content'){$stage='set subtitle placeholder';Set-BriPlaceholder $slide 4 'subtitle' $spec.subtitle 24 $palette.secondary}
                $stage='set date placeholder'
                Set-BriPlaceholder $slide 16 'date' $map.date 12 $palette.secondary
                $stage='set classification placeholder'
                Set-BriPlaceholder $slide 15 'classification' $map.classification 12 $palette.secondary
                $stage='set slide number placeholder'
                Set-BriPlaceholder $slide 13 'slide_number' ([string]$slide.SlideIndex) 12 $palette.secondary
                $stage='set notes'
                Set-BriNotes $slide $spec.notes
                if($spec.role -eq 'content'){$stage='add body';Add-BriBody $slide $spec}
            }
            $stage='check fit'
            $presentation.Tags.Add('BRI_CREATION_MODE','brand-safe-rich')
            $fit=Get-BriFitReport $presentation
            if($fit.errors.Count){throw ('Native fit failed; split/reframe: '+($fit|ConvertTo-Json -Depth 8 -Compress))}
            $stage='save presentation'
            $presentation.SaveAs($output,24)
            return [pscustomobject]@{Output=$output;Slides=$presentation.Slides.Count;RemovedPlaceholders=0;ProtectedPlaceholderRemovals=0;Fit=$fit}
        }
        catch {
            $failure=$_
            $exception=$failure.Exception
            $causes=@()
            while($null -ne $exception){$causes+=[pscustomobject]@{Type=$exception.GetType().FullName;Message=$exception.Message;HResult=('0x{0:X8}' -f $exception.HResult)};$exception=$exception.InnerException}
            $failurePath=$output+'.native-failure.json'
            [pscustomobject]@{Time=(Get-Date).ToString('o');Stage=$stage;SlideIndex=$slideIndex;SpecId=$specId;Pattern=$pattern;Map=$MapPath;Template=$template;Output=$output;Causes=$causes;Position=$failure.InvocationInfo.PositionMessage;Stack=$failure.ScriptStackTrace;ProcessesBefore=$nativeProcesses;ProcessesAfter=@(Get-Process | Where-Object {$_.ProcessName -in @('POWERPNT','EXCEL')} | ForEach-Object {[pscustomobject]@{Id=$_.Id;Name=$_.ProcessName;Version=$_.FileVersion;StartTime=$_.StartTime}})} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $failurePath -Encoding UTF8
            throw [InvalidOperationException]::new("New-BriDeck failed at slide $slideIndex '$specId' ($pattern), stage '${stage}': $($failure.Exception.Message). Evidence: $failurePath",$failure.Exception)
        }
        finally {Close-BriPresentation $presentation;[GC]::KeepAlive($nativeParents)}
    }
}

function Test-BriFit {
    param([string]$InputPath)
    $resolved=(Resolve-Path -LiteralPath $InputPath).Path
    Invoke-BriPowerPoint {
        param($application)
        $presentation=$null
        try {$presentation=Open-BriCopy $application $resolved; Get-BriFitReport $presentation}
        finally {Close-BriPresentation $presentation}
    }
}

function Export-BriDeck {
    param([string]$InputPath,[string]$RenderDirectory)
    $resolved=(Resolve-Path -LiteralPath $InputPath).Path
    if(Test-Path -LiteralPath $RenderDirectory){throw 'Render directory exists; use a fresh directory to avoid stale or overwritten renders'}
    $destination=[IO.Path]::GetFullPath($RenderDirectory)
    [void][IO.Directory]::CreateDirectory($destination)
    Invoke-BriPowerPoint {
        param($application)
        $presentation=$null
        try {
            $presentation=Open-BriCopy $application $resolved
            $presentation.Export($destination,'PNG',1920,1080)
            $presentation.SaveAs((Join-Path $destination 'deck.pdf'),32)
            [pscustomobject]@{Renderer='Microsoft PowerPoint '+$application.Version;Slides=$presentation.Slides.Count;Directory=$destination;Images=@(Get-ChildItem $destination -Filter '*.PNG').Count;VisualReview='pending'}
        }
        finally {Close-BriPresentation $presentation}
    }
}

function Get-BriShape {
    param($Presentation,[int]$SlideId,[int]$ShapeId)
    $slides=@($Presentation.Slides | Where-Object {$_.SlideID -eq $SlideId})
    if($slides.Count -ne 1){throw "Unknown slide ID $SlideId"}
    $shapes=@($slides[0].Shapes | Where-Object {$_.Id -eq $ShapeId})
    if($shapes.Count -ne 1){throw "Unknown shape ID $SlideId/$ShapeId"}
    return $shapes[0]
}

function Test-BriProtected {
    param($Shape)
    if($Shape.Type -eq 13){return $true}
    if($Shape.Name -match '^bri\.(?:logo|logo_backing|artwork|source_note)(?:\.|$)'){return $true}
    if($Shape.Tags.Item('BRI_ROLE') -match '^(?:LOGO|ARTWORK|SOURCE_NOTE)(?:\.|$)'){return $true}
    if($Shape.Tags.Item('BRI_PROTECTED') -eq 'TRUE'){return $true}
    if($Shape.Type -eq 14 -and $Shape.PlaceholderFormat.Type -in @(1,3,4,13,15,16)){return $true}
    return $false
}

function Get-BriSnapshot {
    param($Presentation)
    $snapshot=[ordered]@{}
    foreach($slide in @($Presentation.Slides)){
        foreach($shape in @($slide.Shapes)){
            $key="$($slide.SlideID):$($shape.Id)"
            $runs=@()
            if($shape.HasTextFrame -eq -1 -and $shape.TextFrame.HasText -eq -1){
                foreach($run in @($shape.TextFrame.TextRange.Runs())){$runs+=@{Text=$run.Text;Font=$run.Font.Name;Size=$run.Font.Size;Color=$run.Font.Color.RGB;Bold=$run.Font.Bold;Italic=$run.Font.Italic}}
            }
            $snapshot[$key]=[pscustomobject]@{Name=$shape.Name;Type=$shape.Type;X=$shape.Left;Y=$shape.Top;W=$shape.Width;H=$shape.Height;Runs=$runs;Protected=(Test-BriProtected $shape)}
        }
    }
    return $snapshot
}

function Assert-BriFinalized {
    param($Presentation,[switch]$AllowBlankFields)
    $titles=@{}
    foreach($slide in @($Presentation.Slides)){
        $title=@($slide.Shapes | Where-Object {$_.Type -eq 14 -and $_.PlaceholderFormat.Type -in @(1,3)})
        if($title.Count -ne 1 -or -not $title[0].TextFrame.TextRange.Text.Trim()){throw "Slide $($slide.SlideID) has no unique populated semantic title"}
        $text=$title[0].TextFrame.TextRange.Text.Trim()
        if($titles.ContainsKey($text)){throw 'Duplicate semantic titles'};$titles[$text]=$true
        if($slide.Tags.Item('BRI_ROLE')){
            foreach($type in @(16,15,13)){
                $slots=@($slide.Shapes | Where-Object {$_.Type -eq 14 -and $_.PlaceholderFormat.Type -eq $type})
                if($slots.Count -ne 1 -or (-not $AllowBlankFields -and -not $slots[0].TextFrame.TextRange.Text.Trim())){throw "Missing required protected field $type on $($slide.SlideID)"}
            }
            if($slide.Tags.Item('BRI_ROLE') -eq 'CONTENT'){
                if(@($slide.Shapes | Where-Object {$_.Name -eq 'bri.source_note' -and ($AllowBlankFields -or $_.TextFrame.TextRange.Text.Trim())}).Count -ne 1){throw 'Content source_note missing'}
            }
            elseif(@($slide.Shapes | Where-Object {$_.Type -eq 14 -and $_.PlaceholderFormat.Type -eq 4}).Count -ne 1){throw 'Protected subtitle missing'}
            if(@($slide.CustomLayout.Shapes | Where-Object {$_.Name -eq 'bri.logo'}).Count -ne 1){throw 'Layout logo missing'}
        }
    }
}

function Edit-BriDeck {
    param([string]$InputPath,[string]$OutputPath,[string]$ChangesPath='',[ValidateSet('Populate','Polish','Finalize')][string]$Operation)
    [void](Test-BriPrerequisites)
    $source=(Resolve-Path -LiteralPath $InputPath).Path
    $output=Assert-BriNewOutput $OutputPath $source
    $backup=$output+'.source-backup'+[IO.Path]::GetExtension($source)
    if(Test-Path -LiteralPath $backup){throw 'Backup already exists'}
    if(Test-Path -LiteralPath ($output+'.change-report.json')){throw 'Change report already exists; choose a new output path'}
    $sourceHash=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash
    $changes=if($Operation -eq 'Finalize'){[pscustomobject]@{mode='finalize';edits=@()}}else{Get-Content -LiteralPath $ChangesPath -Raw -Encoding UTF8|ConvertFrom-Json}
    if($Operation -eq 'Populate' -and $changes.mode -ne 'strict-faithful'){throw 'Populate requires strict-faithful changes'}
    if($Operation -eq 'Polish' -and $changes.mode -ne 'repair'){throw 'Polish requires repair changes'}
    Copy-Item -LiteralPath $source -Destination $backup
    Invoke-BriPowerPoint {
        param($application)
        $presentation=$null
        try {
            $presentation=Open-BriCopy $application $source
            $before=Get-BriSnapshot $presentation
            $allowed=@{}
            foreach($edit in $changes.edits){
                $shape=Get-BriShape $presentation $edit.slide_id $edit.shape_id
                $key="$($edit.slide_id):$($edit.shape_id)"
                if($shape.Type -eq 13 -or $shape.Name -match '^bri\.(?:logo|logo_backing|artwork)(?:\.|$)' -or $shape.Tags.Item('BRI_ROLE') -match '^(?:LOGO|ARTWORK)(?:\.|$)'){throw 'Logo, images, and artwork are immutable in this repair API'}
                if($Operation -eq 'Populate'){
                    Assert-BriTextValue $edit.find 'find'
                    if($null -eq $edit.replace){throw 'Missing replacement'}
                    if($shape.HasTextFrame -ne -1){throw 'Target is not text'}
                    $range=$shape.TextFrame.TextRange
                    $runMatches=@()
                    for($runIndex=1;$runIndex -le $range.Runs().Count;$runIndex++){
                        $run=$range.Runs($runIndex,1);$search=0
                        while($search -le $run.Text.Length-$edit.find.Length){
                            $position=$run.Text.IndexOf([string]$edit.find,$search,[StringComparison]::Ordinal)
                            if($position -lt 0){break}
                            $runMatches+=@{Run=$run;Start=$position+1};$search=$position+$edit.find.Length
                        }
                    }
                    if($runMatches.Count -ne 1){throw "Find must match exactly once inside one existing run ($key)"}
                    $match=$runMatches[0];$match.Run.Characters($match.Start,$edit.find.Length).Text=[string]$edit.replace
                }
                else {
                    switch($edit.operation){
                        'set_text_color' {if($shape.HasTextFrame -ne -1){throw 'Not text'};$shape.TextFrame.TextRange.Font.Color.RGB=ConvertTo-BriColor $edit.color}
                        'set_geometry' {
                            foreach($field in @('x','y','w','h')){if($null -eq (Get-BriField $edit $field)){throw 'Incomplete geometry'}}
                            if($edit.x -lt 0 -or $edit.y -lt 0 -or $edit.w -le 0 -or $edit.h -le 0 -or $edit.x+$edit.w -gt $presentation.PageSetup.SlideWidth -or $edit.y+$edit.h -gt $presentation.PageSetup.SlideHeight){throw 'Repair geometry outside slide'}
                            $shape.Left=[single]$edit.x;$shape.Top=[single]$edit.y;$shape.Width=[single]$edit.w;$shape.Height=[single]$edit.h
                        }
                        'set_fill' {$shape.Fill.Solid();$shape.Fill.ForeColor.RGB=ConvertTo-BriColor $edit.color}
                        'delete_shape' {
                            $deletions=Get-BriField $changes 'allow_delete_shape_ids' @()
                            if($key -notin $deletions -or $before[$key].Protected){throw 'Deletion absent from allowlist or targets a protected role'}
                            $shape.Delete()
                        }
                        default {throw "Unsupported repair operation: $($edit.operation)"}
                    }
                }
                $allowed[$key]=$true
            }
            Assert-BriFinalized $presentation -AllowBlankFields:($Operation -ne 'Finalize')
            $fit=Get-BriFitReport $presentation
            if($fit.errors.Count){throw ('Edited content does not fit; no resizing fallback: '+($fit|ConvertTo-Json -Depth 8 -Compress))}
            $after=Get-BriSnapshot $presentation
            foreach($key in $before.Keys){
                if(-not $allowed.ContainsKey($key) -and (($before[$key]|ConvertTo-Json -Depth 8 -Compress) -ne ($after[$key]|ConvertTo-Json -Depth 8 -Compress))){throw "Unexpected unapproved mutation $key"}
                if($before[$key].Protected -and -not $after.Contains($key)){throw 'Protected shape removed'}
            }
            $presentation.SaveAs($output,24)
            Close-BriPresentation $presentation;$presentation=$null
            $presentation=Open-BriCopy $application $output
            Assert-BriFinalized $presentation -AllowBlankFields:($Operation -ne 'Finalize')
            $reopenFit=Get-BriFitReport $presentation
            if($reopenFit.errors.Count){throw 'Reopened output does not fit'}
            if((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash -ne $sourceHash){throw 'Source changed during operation; refuse success'}
            $report=[pscustomobject]@{Output=$output;Backup=$backup;SourceSha256=$sourceHash;OutputSha256=(Get-FileHash $output -Algorithm SHA256).Hash;Mode=$changes.mode;AppliedEdits=@($changes.edits).Count;RemovedPlaceholders=0;ProtectedPlaceholderRemovals=0;Fit=$reopenFit;Preservation='Native snapshot checked; run independent OOXML baseline validation'}
            $report|ConvertTo-Json -Depth 15|Set-Content -LiteralPath ($output+'.change-report.json') -Encoding UTF8
            return $report
        }
        finally {Close-BriPresentation $presentation}
    }
}

Export-ModuleMember -Function *-Bri*
