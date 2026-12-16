import platform
import psutil
import subprocess 
import datetime

salud_del_sistema = {
    "Sistema operativo": platform.system(),
    "Version": platform.release(),
    "Arquitectura": platform.machine() 
}

for clave, valor in salud_del_sistema.items():    
    print(f"{clave}: {valor}")

#Estado del CPU sin Interfaz Grafica

Estado_Cpu = psutil.cpu_percent(interval=2)
print(f"Uso de CPU: {Estado_Cpu}% ")

#Estado de la memoria sin Interfaz Grafica

memoria_virtual = psutil.virtual_memory()
print(f"Uso de memoria: {memoria_virtual.percent}% ")

print(memoria_virtual)

#Estado del disco sin Interfaz Grafica

Disco_1=psutil.disk_usage('C:\\')

print(f"Uso de disco: {Disco_1.percent}% ")

print(Disco_1)

try:
    Disco_2=psutil.disk_usage('D:\\')
    print(f"Uso de disco D: {Disco_2.percent}% ")
    print(Disco_2)
except FileNotFoundError:
    print("No hay disco D: en este equipo")

#Comprobacion de conexion a intenet y la velocidad del envio de paquetes (servicio)

producto = subprocess.run(["ping", "-n", "4" , "8.8.8.8"], capture_output=True, text=True)

if producto.returncode == 0:
    print("Conexión a Internet: Conectado")
else:
    print("Conexión a Internet: No Conectado")



#Comprobacion de Dominio 

Dominio = subprocess.run(["ping", "-n", "4", "www.google.com"], capture_output=True, text=True)

if Dominio.returncode == 0:
    print("Conexión a Google: Conectado")
else:
    print("Conexión a Google: No Conectado")


#Dominio Firefox

Firefoox= subprocess.run(["ping", "-n" ,"4", "www.firefox.com"], capture_output=True, text=True)

if Firefoox.returncode == 0:
    print("Conexión a Firefox: Conectado")
else:
    print("Conexión a Firefox: No Conectado")


historial= []

for historia in psutil.process_iter(['pid', 'name', 'cpu_percent']):
    try:
        historial.append(historia.info)
    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
        continue



#Administrador de tareas: los 10 proceso en modo interfaz grafica 

historial_ordenando= sorted(historial, key=lambda p: p['cpu_percent'], reverse=True)
for proceso in historial_ordenando [:10]:
    print(f"Proceso: {proceso['name']}, Uso de CPU: {proceso['cpu_percent']}%") 




#Calculo del tiempo de actividad del sistema
tiempo_arranque= datetime.datetime.fromtimestamp(psutil.boot_time())
tiempo_actual= datetime.datetime.now() #para eztablecer el tiempo actual del sistema
duracion = tiempo_actual - tiempo_arranque #Encaragdo de dtermianr el tiempo exacto de encendido del sistema

print(f"Tiempo de Encendido: {duracion}")
