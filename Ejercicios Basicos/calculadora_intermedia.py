
#bucle
import math


while True:
    try:
        opciones=input("\n Eliga la opcion matematica que desea realizar: \n a.- Suma \n b.- Resta \n c.- Multiplicación \n d.- División \n e.- Potencia \n f.-Salir \n Valor:  ")
        #Conjunto de operaciones matematicas   

        #Suma
        if opciones == "a":
            print("\n Usted eligio la suma \n")
            num1=int(input("Por Favor introduzca su 1er número: "))
            num2=int(input("Por Favor introduzca su 2do número: ")) 
            if num1<=99999 and num2<=99999:
                sum=num1+num2
                print(f"\n El resultado es de: {sum} \n")
            else:
                print("\n Error \n")
            #Resta
        elif opciones == "b": 
            print("\n Usted eligio la resta \n")
            num1=int(input("Por Favor introduzca su 1er número: "))
            num2=int(input("Por Favor introduzca su 2do número: ")) 
            if num1<=99999 and num2<=99999:
                res=num1-num2
                print(f"\n El resultado de la resta es de: {res} \n")
            else:
                    print("\n Error \n")
            #Multiplicación
        elif opciones == "c":
            print("\n Usted eligio la multiplicación \n")
            num1=int(input("Por Favor introduzca su 1er número: "))
            num2=int(input("Por Favor introduzca su 2do número: ")) 
            if num1<=99999 and num2<=99999:
                mul=num1*num2
                print(f"\n El resultado de la multiplicación es de: {mul} \n")
            else:
                    print("\n Error \n")
        #División
        elif opciones == "d":
            print("\n Usted eligio la división \n")
            num1=int(input("Por Favor introduzca su 1er número: "))
            num2=int(input("Por Favor introduzca su 2do número: ")) 
            if num2!=0 and num1<=99999 and num2<=99999:
                div=num1/num2
                print(f"\n El resultado de la división es de: {div} \n")
            else:
                print("\n Error: No se puede dividir por cero \n")
    #potencia
        elif opciones == "e":
            print("\n Usted eligio la potencia \n")
            num1=int(input("Por Favor introduzca su 1er número: "))
            num2=int(input("Por Favor introduzca su 2do número: "))
            if num1<=99999 and num2<=99999:
                pot=math.pow(num1,num2)
                print(f"\n El resultado de la potencia es de: {pot} \n")
            else:
                print("\n Error \n")
    
        elif opciones == "f":
            print("\n Finalizando el programa \n")
            break
        else:
            print("\n Esa opción no existe, elige de la a a la f \n")
    except ValueError:
        print("Por favor introduce solo números enteros")
