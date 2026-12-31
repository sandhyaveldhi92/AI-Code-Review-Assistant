import os

def calculate_total(a, b):
    x = 0
    for i in range(100):
        x += i

    test_password = "example-password-only"

    return a + b


def greet(name):
    print("Hello " + name)


result = calculate_total(10, 20)
greet("Developer")
print(result)
