def add(a: float, b: float) -> float:
    return a + b


def subtract(a: float, b: float) -> float:
    return a - b


def multiply(a: float, b: float) -> float:
    return a * b


def divide(a: float, b: float) -> float:
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a / b


def main() -> None:
    print("Simple Calculator")

    try:
        first = float(input("Enter the first number: "))
        operator = input("Enter an operator (+, -, *, /): ").strip()
        second = float(input("Enter the second number: "))

        operations = {
            "+": add,
            "-": subtract,
            "*": multiply,
            "/": divide,
        }

        if operator not in operations:
            raise ValueError("Invalid operator")

        print(f"Result: {operations[operator](first, second)}")
    except (ValueError, ZeroDivisionError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
