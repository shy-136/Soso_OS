# stt.ps1 - 用系统自带中文语音识别引擎把 wav 转成文字
# 用法: powershell -NoProfile -ExecutionPolicy Bypass -File stt.ps1 -WavFile "输入.wav" -ResultFile "结果.txt"
param(
    [Parameter(Mandatory=$true)][string]$WavFile,
    [Parameter(Mandatory=$true)][string]$ResultFile
)
Add-Type -AssemblyName System.Speech
$utf8 = New-Object System.Text.UTF8Encoding($false)
$ri = [System.Speech.Recognition.SpeechRecognitionEngine]::InstalledRecognizers() | Select-Object -First 1
if ($ri -eq $null) {
    [System.IO.File]::WriteAllText($ResultFile, "__ERR_NO_RECOGNIZER__", $utf8)
    exit 1
}
$r = New-Object System.Speech.Recognition.SpeechRecognitionEngine($ri)
try {
    $r.SetInputToWaveFile($WavFile)
} catch {
    [System.IO.File]::WriteAllText($ResultFile, "__ERR_WAV__", $utf8)
    exit 1
}
$g = New-Object System.Speech.Recognition.DictationGrammar
$r.LoadGrammar($g)
$res = $r.Recognize()
if ($res -ne $null -and $res.Text) {
    [System.IO.File]::WriteAllText($ResultFile, $res.Text, $utf8)
} else {
    [System.IO.File]::WriteAllText($ResultFile, "", $utf8)
}
