$ErrorActionPreference = 'Stop'
Write-Host "=== JARVIS: instalacion guiada para Windows ===" -ForegroundColor Cyan
Write-Host "Instala Ollama, Python y Tailscale si faltan. Requiere Internet y permisos en Windows."
$ok=Read-Host "Deseas continuar? (S/N)"
if ($ok -notin @('s','S','si','SI','Si')) { Write-Host "Cancelado"; exit 0 }
if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
  Write-Host "Falta winget. Instala App Installer desde Microsoft Store y vuelve a ejecutar." -ForegroundColor Red
  exit 1
}
function Ensure-Program($command,$package) {
 if (-not (Get-Command $command -ErrorAction SilentlyContinue)) {
   Write-Host "Instalando $package ..."
   winget install --id $package --exact --accept-package-agreements --accept-source-agreements
   if ($LASTEXITCODE -ne 0) { throw "No se pudo instalar $package" }
 }
}
Ensure-Program 'ollama' 'Ollama.Ollama'
$ollama = Get-Command ollama -ErrorAction SilentlyContinue
if (-not $ollama) {
 $path=Join-Path $env:LOCALAPPDATA 'Programs\Ollama\ollama.exe'
 if(Test-Path $path){$ollama=@{Source=$path}} else {throw "Reabre PowerShell para actualizar PATH y ejecuta de nuevo"}
}
Ensure-Program 'py' 'Python.Python.3.12'
$py = Get-Command py -ErrorAction SilentlyContinue
if(-not $py) {throw "Python instalado pero py no esta en PATH. Reabre terminal y ejecuta de nuevo"}
Ensure-Program 'tailscale' 'Tailscale.Tailscale'
$ts=Get-Command tailscale -ErrorAction SilentlyContinue
if(-not $ts){
 $path='C:\Program Files\Tailscale\tailscale.exe'
 if(Test-Path $path){$ts=@{Source=$path}}else{throw "Reabre PowerShell para actualizar PATH y ejecuta de nuevo"}
}
Write-Host "Descargando modelo ligero para JARVIS..." -ForegroundColor Cyan
& $ollama.Source pull 'qwen2.5:0.5b'
if($LASTEXITCODE -ne 0){throw "No se pudo descargar el modelo; comprueba Ollama"}
$folder=Join-Path $env:LOCALAPPDATA 'JarvisLocal'
New-Item -ItemType Directory -Force -Path $folder | Out-Null
$bridge=Join-Path $folder 'ollama_bridge.py'
Invoke-WebRequest -Uri 'https://raw.githubusercontent.com/adamkhattouti999-prog/jarvisss/main/ollama_bridge.py' -OutFile $bridge
Write-Host "Iniciando servidor JARVIS local..."
Start-Process -FilePath $py.Source -ArgumentList @('-3.12', ('"'+$bridge+'"')) -WorkingDirectory $folder
Start-Sleep -Seconds 2
Write-Host "Inicia sesion en Tailscale si aun no lo has hecho." -ForegroundColor Yellow
& $ts.Source status
Write-Host "Configurando acceso privado HTTPS: puede pedir permisos de administrador y certificado."
& $ts.Source serve --bg 8765
Write-Host "Estado de Tailscale Serve:"
& $ts.Source serve status
Write-Host ""
Write-Host "Abre JARVIS en tu iPhone y ve a Conexion." -ForegroundColor Green
Write-Host "URL: utiliza el dominio HTTPS que aparece arriba + /v1/chat/completions"
Write-Host "Modelo: qwen2.5:0.5b"
Write-Host "La clave privada esta en el PC, archivo: $folder\.jarvis_token"
Write-Host "Para verla: Get-Content '$folder\.jarvis_token'"
Write-Host "Activa Tailscale en el iPhone con la MISMA cuenta."
Write-Host "NO compartas la clave ni publiques la carpeta JarvisLocal."
Read-Host "Pulsa ENTER para cerrar"
