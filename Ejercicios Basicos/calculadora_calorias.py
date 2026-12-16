#cal total

while True :
    try:
        print("             (----Bienvenido a la calculadora de Entrenamiento----)")
        opcion=(int(input("\n Eliga la opcion que deseas seleccionar:  \n \n 1) Calcular calorias \n 2) Salir del programa \n \n Opcion: ")))
        if opcion==1:
            while True:
                try:
                    Ganar_Perder = input("\n Eliga su opcion: \n a) Ganar Peso \n b) Perder Peso \n c) Salir \n Opcion: " )

                    if Ganar_Perder == "a":
        
                        Peso=(float(input("Ingrese  su peso exacto en Kg: \n "))) 
                        Ps_ganar=(float(input("Introduzca la cantidad de peso que desea ganar en Kg: \n ")))

                        cal_cons=(float(input("Ingrese la cantidad de calorias que consumio en el dia: \n ")))
                        cal_que=(float(input("Ingrese las calorias quemadas por el dia: \n ")))

                        #peso a llegar
                        Des=Peso+Ps_ganar
                        #Calculo de balance calorico diario

                        Bal_D=cal_cons-cal_que

                        #Conversion de calorias a kilos

                        cont_cal=Bal_D/7700

                        #Peso determinado por el usuario

                        total=Peso+cont_cal

                        print(f" Felicidades acabas de ganar {cont_cal:.2f} kg. Tu meta era: {Des:.2f} Kg , te falta {Des-total:.2f} kg \n")

                    elif Ganar_Perder == "b":
        
                        Peso2=(float(input("Ingrese  su peso exacto en Kg: \n "))) 

                        Ps_perder=(float(input("Cuantos kg desea perder: \n ")))

                        # Kilos que deseamos a perder o ganar
                        K_perder= Peso2-Ps_perder

                        cal_cons2=(float(input("Ingrese la cantidad de calorias que consumio en el dia: \n ")))
                        cal_que2=(float(input("Ingrese las calorias quemadas por el dia: \n ")))

                        #Calculo de balance calorico diario

                        Bal_D2=cal_cons2-cal_que2

                        #Conversion de calorias a kilos

                        cont_cal=Bal_D2/7700

                        # Peso final proyectado

                        p_final=Peso2-cont_cal

                        #Peso determinado por el usuario

                        total=p_final-K_perder

                        print(f" Felicidades acabas de perder {cont_cal:.2f} kg. Tu meta era: {K_perder:.2f} Kg , te falta {total:.2f} kg \n")
                        
                    elif Ganar_Perder== "c":
                        print("Gracias por usar la calculadora de entrenamiento, hasta pronto")
                        break
                    
                    else:
                        print("El valor que Introdujo no existe, por favor introduzca los valores a) , b) , c) \n")
                except ValueError:
                    print("El valor que Introdujo no existe, por favor introduzca solo numeros enteros \n")
        elif opcion==2:
            print("Gracias por usar la calculadora de entrenamiento, hasta pronto")
            break
    except ValueError:
        print("El valor que Introdujo no existe, por favor introduzca solo numeros enteros \n")
