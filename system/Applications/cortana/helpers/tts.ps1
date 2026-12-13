# tts.ps1 - 用系统自带中文语音让 Cortana 说话
# 用法: powershell -NoProfile -ExecutionPolicy Bypass -File tts.ps1 -TextFile "路径\to\要说的文本.txt" [-Voice "Microsoft Huihui Desktop"]
param(
    [Parameter(Mandatory=$true)][string]$TextFile,
    [string]$Voice = "Microsoft Huihui Desktop"
)
Add-Type -AssemblyName System.Speech
try {
    $text = [System.IO.File]::ReadAllText($TextFile, [System.Text.Encoding]::UTF8)
    $t = New-Object System.Speech.Synthesis.SpeechSynthesizer
    try { $t.SelectVoice($Voice) } catch { }
    $t.Rate = 0
    $t.Speak($text)
}
catch {
    Write-Output ("TTS_ERR: " + $_.Exception.Message)
    exit 1
}
