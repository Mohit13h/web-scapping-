def out_call():
    print("This is an out call function")


def func():
    a = 3
    if a > 3:
        print("a is greater than 3")
    else:
        out_call()

if __name__ == "__main__":
    func()