""" CALCULADORA """

def suma(num1:float,num2:float) -> float:
    return num1 + num2

def resta(num1:float,num2:float) -> float:
    return num1 - num2

def multiplicar(num1, num2):
    return num1 * num2

def division(num1:float, num2:float) -> float:
    if num2 == 0:
        raise ValueError("No se puede dividir entre cero")
    return num1 / num2


