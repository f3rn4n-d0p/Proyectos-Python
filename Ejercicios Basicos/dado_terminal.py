import random

dado=["1","2","3","4","5","6"]

print("\n Bienvendo al dado virtual por favor seleccione el boton integrado al cuadro: \n")

def tirar():
    resultado=random.choice(dado)
    print(f"Tu resultado es de: {resultado} \n")
    return resultado

tirar()
