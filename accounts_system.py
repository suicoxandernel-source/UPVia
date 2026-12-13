def are_you_sure():
    while True:
        confirm = input("Are you sure you wish to proceed? (y or n) ").lower().strip()
        match confirm:
            case "y":
                return True
            case "n":
                print("You are given another chance to change things\n")
                return False
            case _:
                print("[ERROR] : Invalid Choice Inputted\n")

def password_input():
    special_sym = "!@#$%^&*()`~-_=+[|\\:;'\",<.>/?]"

    instructions = """\t- Must be at least 8 characters
\t- Must have at least one digit
\t- Must have at least one lower and upper case letter
\t- Must contain a special character"""

    while True:
        password = input("Enter your password here (enter inst for instructions): ")

        contains_digit = any(char.isdigit() for char in password)
        contains_low = any(char.islower() for char in password)
        contains_up = any(char.isupper() for char in password)
        length_check = len(password) >= 8
        contains_special = any(char in special_sym for char in password)
        strength = sum([contains_digit, contains_low, contains_up, length_check, contains_special])
    
        if password == "inst":
            print("%s\n" % (instructions))
            continue
        if strength <= 2:
            print("Weak Password Strength")
            exit = are_you_sure()
        elif strength <= 4:
            print("Medium Password Strength")
            exit = are_you_sure()
        elif strength == 5:
            print("Strong Password Strength")
            exit = True

        if exit:
            return password

def choose_mode():
    while True:
        print("\nChoose your mode from the following:\n1.Rider\n2.Customer")
        chosen = input("Enter either the number or text: ").lower().strip()
        match chosen:
            case "rider" | "1":
                return "rider"
            case "customer" | "2":
                return "customer"
            case _:
                print("[INVALID] : Input was not in the choices")

def register_account(accounts_and_passwords):
    while True:
        username = input("\nEnter a username: ")
        if username in accounts_and_passwords.keys():
            print("===Username taken===")
        elif username == "":
            print("===Username cannot be blank===")
        else:
            print("Username added to database")
            accounts_and_passwords.setdefault(username, [])
            break
    password = password_input()
    print("Password added to database")
    accounts_and_passwords[username].append(password)
    mode = choose_mode()
    accounts_and_passwords[username].append(mode)
    print("\nChosen username: %s\nChosen password: %s\nChosen mode: %s" % (username, password, mode.title()))

def account_login(accounts_and_passwords):
    for attempt in range(5):
        print("\nLog in to your account here. You have %d attempts" % (5-attempt))
        username = input("Enter your username: ")
        password = input("Enter your password: ")
        if username not in accounts_and_passwords:
            print("[INVALID] : Username not found in database")
        else:
            if accounts_and_passwords[username][0] == password:
                print("\n=====Log in Successful=====\n")
                return username, accounts_and_passwords[username][1], True
            else:
                print("[INVALID] : Wrong password")
    else:
        print("[Out of attempts, try again later]")
        return None, None, False

