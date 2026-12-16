# Visor de logs: detector de fuerza bruta

Script en Python que lee los intentos fallidos de inicio de sesión de Windows (exportados a CSV), cuenta cuántos hizo cada IP y marca como sospechosas las que tienen 3 intentos o más. Guarda el resultado en `reporte_alertas.csv`.

## Cómo usarlo

1. Exporta los eventos fallidos (ID 4625) desde PowerShell, como administrador:

```powershell
Get-WinEvent -FilterHashtable @{LogName='Security'; Id=4625} | Select-Object TimeCreated, Message | Export-Csv eventos_login.csv -NoTypeInformation -Encoding UTF8
```

2. Corre el script con ese archivo:

```
python visor_logs.py eventos_login.csv
```

Si no le pasas archivo, usa `eventos_login_ejemplo.csv`, que son datos inventados (con IP de documentación) para probarlo sin exponer logs reales.

El umbral se cambia en la variable `UMBRAL_SOSPECHOSO`.

## Pendiente

- En los eventos reales aparece "Account Name" dos veces y el script toma la primera. Falta tomar la del usuario que intentó entrar.
