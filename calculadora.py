""" CALCULADORA """


def suma(num1:float,num2:float) -> float:
    return num1 + num2

def resta(num1:float,num2:float) -> float:
    return num1 - num2

def division(num1:float, num2:float) -> float:
	if num2 == 0:
		raise ValueError("No se puede dividir entre cero")
	return num1 / num2



def multiplicar(num1, num2):
    return num1 * num2

def division(num1:float, num2:float) -> float:
    if num2 == 0:
        raise ValueError("No se puede dividir entre cero")
    return num1 / num2


def mostrar_menu():
    print('''Seleccione una operación:
        1 - Suma
        2 - Resta
        3 - Multiplicación
        4 - División
        0 - Salir
    ''')

def main():
    while True:
        mostrar_menu()
        opcion = input("Opción: ")

        if opcion == "0":
            break

        num1 = float(input("Ingrese el primer número: "))
        num2 = float(input("Ingrese el segundo número: "))

        if opcion == "1":
            resultado = suma(num1, num2)
        elif opcion == "2":
            resultado = resta(num1, num2)
        elif opcion == "3":
            resultado = multiplicar(num1, num2)
        elif opcion == "4":
            resultado = division(num1, num2)
        else :
            print("Ingrese un número correcto")

        print(f" Resultado: {resultado}")


if __name__ == "__main__":
    main()


