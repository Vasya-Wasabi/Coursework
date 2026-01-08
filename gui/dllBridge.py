import ctypes

# Підключаєм DLL
dll = ctypes.CDLL("cpp\\logic.dll")

# Налаштування функції generateSecret: не приймає аргументи і не повертає значення
dll.generateSecret.argtypes = []
dll.generateSecret.restype = None

# Налаштування функції makeAttempt: приймає аргумент - вказівник на char (C-рядок)
# та повертає значення типу int
dll.makeAttempt.argtypes = [ctypes.c_char_p]
dll.makeAttempt.restype = ctypes.c_int

# Налаштування функції showSecret: не приймає аргументи та повертає вказівник на char (C-рядок)
dll.showSecret.argtypes = []
dll.showSecret.restype = ctypes.c_char_p

# Викликаємо функцію generateSecret для генерації секретного числа при запуску гри
dll.generateSecret()

# makeAttempt: функція-обгортка, яка передає спробу гравця у DLL для перевірки 
def makeAttempt(guess):
    return dll.makeAttempt(guess.encode())

# generateNewSecret: функція-обгортка для генерації нового секретного числа
# на початку нової гри
def generateNewSecret():
    dll.generateSecret()

# getSecret: функція-обгортка для отримання секретного числа з DLL
def getSecret():
    return dll.showSecret().decode()