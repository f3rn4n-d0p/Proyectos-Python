import random
import tkinter as tk

dado=["1","2","3","4","5","6"]

print("\n Bienvendo al dado virtual por favor seleccione el boton integrado al cuadro \n")

def tirar():
    resultado=random.choice(dado)
    etiqueta.config(text=f"Tu resultado es: {resultado}")

root = tk.Tk()
root.geometry("300x200")
root.title("Dado Virtual")

etiqueta = tk.Label(root, text="Presiona para sacar un número" )
etiqueta.pack(pady=20)


boton = tk.Button(root, text="Dame un Click", command=tirar)
boton.pack(pady=20)

root.mainloop()
