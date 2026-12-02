param([string]$Src, [string]$Pdf)
# Export a .docx to PDF with a separate hidden Word session; never closes a Word the user already has open.
$w = New-Object -ComObject Word.Application
$pre = $w.Documents.Count
$w.Visible = $false
$doc = $w.Documents.Open($Src, $false, $true)
$doc.ExportAsFixedFormat($Pdf, 17)
$pages = $doc.ComputeStatistics(2)
$doc.Close($false)
if ($pre -eq 0) { $w.Quit() }
"pages: $pages"
