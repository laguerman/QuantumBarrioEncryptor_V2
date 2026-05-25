# 1. Asegurar herramientas
Write-Host "--- Verificando herramientas ---" -ForegroundColor Cyan
pip install pipreqs --quiet

# 2. Generar con Encoding UTF-8 (Esto arregla el UnicodeDecodeError)
Write-Host "--- Escaneando dependencias (UTF-8 Mode) ---" -ForegroundColor Cyan
# Forzamos encoding utf-8 para que no falle con tildes o caracteres raros
pipreqs . --force --ignore .venv --encoding utf-8

# Verificamos si pipreqs tuvo éxito
if ($LASTEXITCODE -ne 0) {
    Write-Host "ATENCION: pipreqs falló. Usando pip freeze como alternativa segura." -ForegroundColor Yellow
    pip freeze > requirements.txt
}

# 3. Actualizar solo lo que realmente quedó en el archivo
Write-Host "--- Actualizando dependencias a la última versión ---" -ForegroundColor Cyan
if (Test-Path requirements.txt) {
    $packages = Get-Content requirements.txt
    foreach ($pkg in $packages) {
        if ($pkg -match '^([^=<> ]+)') {
            $name = $matches[1]
            # Evitamos actualizar pipreqs o herramientas de sistema
            if ($name -notmatch "pipreqs|pip-review|setuptools") {
                Write-Host "Actualizando: $name" -ForegroundColor Yellow
                try {
                    # Intentamos actualizar el paquete
                    pip install $name --upgrade --quiet
                    Write-Host "Actualizado: $name" -ForegroundColor Green
                } catch {
                    # En caso de error, mostramos un mensaje
                    Write-Host "Error actualizando: $name" -ForegroundColor Red
                    # Registrar el error en el log
                    Add-Content "update-reqs.log" "$(Get-Date) - Error actualizando: $name"
                }
            }
        }
    }
}

# 4. Guardar resultado final
pip freeze > requirements.txt
Write-Host "--- ¡Proceso finalizado con éxito! ---" -ForegroundColor Green

# 5. Log de actividad
$logMessage = "$(Get-Date) - Proceso de actualización completado"
Add-Content "update-reqs.log" $logMessage
Write-Host "--- Log guardado en 'update-reqs.log' ---" -ForegroundColor Green