# Diagnóstico del sistema

Muestra en la terminal el estado de la computadora:

- Sistema operativo, versión y arquitectura
- Uso de CPU, memoria y disco
- Los 10 procesos que más CPU usan
- Tiempo que lleva encendida
- Prueba de conexión con `ping` a 8.8.8.8, Google y Firefox

## Cómo usarlo

```
pip install -r requirements.txt
python diagnostico_sistema.py
```

Está hecho para Windows (usa `ping -n` y la unidad `C:`).

## Pendiente

- Hacerlo funcionar también en Linux.
