$docxPath = 'C:\Users\Harsha\OneDrive\Desktop\TeluguBridge_Project_Presentation_Architecture.docx'
$pdfPath = 'C:\Users\Harsha\OneDrive\Desktop\TeluguBridge_Project_Presentation_Architecture.pdf'
$artifactPdf = 'C:\Users\Harsha\.gemini\antigravity\brain\b88cbe32-5e06-46b3-b3b5-4d3de0741b89\TeluguBridge_Project_Presentation_Architecture.pdf'

try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false
    $doc = $word.Documents.Open($docxPath)
    $doc.SaveAs([ref]$pdfPath, [ref]17) # 17 = wdFormatPDF
    $doc.SaveAs([ref]$artifactPdf, [ref]17)
    $doc.Close()
    $word.Quit()
    [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    Write-Host "PDF successfully created at Desktop and Artifact directory!"
} catch {
    Write-Host "Could not convert via Word COM: " $_.Exception.Message
}
