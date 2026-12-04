@echo off
setlocal
chcp 65001 >nul
title DALIL en ligne - demarrage
cd /d "%~dp0"

rem ---------------------------------------------------------------------------
rem  DALIL accessible depuis n'importe quel telephone, en https, sans hebergeur (04/12/2026) :
rem  le PC fait serveur et un tunnel Cloudflare gratuit lui donne une adresse publique.
rem  - L'adresse (https://....trycloudflare.com) change a chaque lancement : elle s'affiche ci-dessous.
rem  - Le PC doit rester allume, DALIL lance. Fermer les fenetres DALIL coupe l'acces.
rem  - Donnees fictives seulement : DALIL est alors joignable depuis l'etranger (loi 18-07).
rem ---------------------------------------------------------------------------
if not exist "tools\cloudflared\cloudflared.exe" (
  echo [ERREUR] tools\cloudflared\cloudflared.exe introuvable.
  echo Telechargez-le depuis https://github.com/cloudflare/cloudflared/releases/latest
  echo ^(cloudflared-windows-amd64.exe, renomme en cloudflared.exe^).
  pause & exit /b 1
)
if not exist "backend\.venv\Scripts\python.exe" (
  echo [ERREUR] Lancez d'abord DEMARRER-DALIL.bat une fois ^(installation^).
  pause & exit /b 1
)

rem Cle qui signe les connexions : propre a ce PC, jamais celle du code public (sinon n'importe qui se ferait
rem passer pour un autre compte). Creee une fois, gardee dans backend\.secret-en-ligne (hors git).
if not exist "backend\.secret-en-ligne" (
  backend\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))" > "backend\.secret-en-ligne"
)
set /p DALIL_JWT_SECRET=<"backend\.secret-en-ligne"
rem Cle de la double authentification : une autre, propre a ce PC, gardee hors git (docs\securite.md)
if not exist "backend\.secret-totp-en-ligne" (
  backend\.venv\Scripts\python -c "import secrets; print(secrets.token_urlsafe(48))" > "backend\.secret-totp-en-ligne"
)
set /p DALIL_TOTP_KEY=<"backend\.secret-totp-en-ligne"
rem DALIL est alors sur Internet : l'administration exige la double authentification (Mon compte > Securite)
set "DALIL_ADMIN_REQUIRE_2FA=true"
set "DALIL_EN_LIGNE=1"
rem Adresse reelle de chaque visiteur (limites d'essais, decomptes "une fois par client") : ecrite par Cloudflare
set "DALIL_PROXY_IP_HEADER=cf-connecting-ip"

echo.
echo  ===== DALIL en ligne =====
echo  Ouverture du tunnel Cloudflare...
set "TUNNEL_LOG=%TEMP%\dalil-tunnel.log"
if exist "%TUNNEL_LOG%" del "%TUNNEL_LOG%"
start "DALIL - Tunnel (ne pas fermer)" /D "%~dp0" cmd /k tools\cloudflared\cloudflared.exe tunnel --no-autoupdate --url http://localhost:3000 --logfile "%TUNNEL_LOG%"
set "TUNNEL_URL="
for /f "usebackq delims=" %%u in (`powershell -NoProfile -Command "for($i=0;$i -lt 60;$i++){ if(Test-Path $env:TUNNEL_LOG){ $m=Select-String -Path $env:TUNNEL_LOG -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' | Select-Object -First 1; if($m){ $m.Matches[0].Value; break } }; Start-Sleep 1 }"`) do set "TUNNEL_URL=%%u"
if defined TUNNEL_URL (
  echo %TUNNEL_URL%| clip
  echo.
  echo  ******************************************************************
  echo    Adresse publique de DALIL ^(copiee, a coller sur le telephone^) :
  echo    %TUNNEL_URL%
  echo  ******************************************************************
  echo   Elle marche des que le site ci-dessous est pret ^(1 a 3 minutes^).
  echo.
) else (
  echo  [ATTENTION] Adresse du tunnel pas encore trouvee : regardez la fenetre "DALIL - Tunnel".
)
call DEMARRER-DALIL.bat
