import accounts_system as acc
import pabakal_mode as bakal

import json
import time
import threading
from pathlib import Path
import sys

DB_folder = Path("Database_Folder")
DB_folder.mkdir(exist_ok=True)
REQUESTS = DB_folder / "requests.json"
ACCOUNTS = DB_folder / "accounts.json"
STOCK = DB_folder / "grocery_stock.json"

AREAS = {
    "CAS Area": ["College of Arts and Sciences (CAS)", "College Union Building (CUB)", "Old Admin", "Old Library", "Pidlaoan Hall (CFOS)"],
    "SoTech Area": ["School of Technology (SoTech)", "Philippine Genome Center (PGC)", "New University Library"],
    "Main Road": ["New Admin Building","College of Management (CM)","Health Services Unit (HSU)"],
    "Dorm Area": ["Balay Kanlaon", "Balay Madyaas", "Balay Gumamela","Balay Lampirong","Balay Miagos","International Dorm"],
}

# =======================================================================================================================================================================================================
# Load and Save for the Database(s)

def load_DB(DB):
    if not DB.exists():
        return {}
    try:
        with DB.open(encoding="utf-8") as json_file:
            retrieved = json.load(json_file)
            return retrieved
    except json.JSONDecodeError:
        return {}

def save_DB(DB, records):
    with DB.open("w", encoding="utf-8") as json_file:
        json.dump(records, json_file, indent=4)

# =======================================================================================================================================================================================================

def accounts_database(accounts_file):
    login = False
    accounts_and_passwords = load_DB(accounts_file)
    save_DB(accounts_file, accounts_and_passwords)
    choices = """1 = Register Account
2 = Login Account
3 = View Accounts
4 = View Choices
5 = Enter UPVia"""
    print("\nHere's what you can do: \n%s" % (choices))
    while True:
        act = input("\nEnter chosen action (1-2-3-4-5): ")
        match act:
            case "1":
                acc.register_account(accounts_and_passwords)
                print("[Saving...]")
                time.sleep(3)
                save_DB(accounts_file, accounts_and_passwords)
                print("======= [ACCOUNT DATA SAVED] =======")

            case "2":
                if len(accounts_and_passwords) == 0:
                    print("[NO ACCOUNTS STORED]")
                else:
                    username, role, login = acc.account_login(accounts_and_passwords)
            case "3":
                if len(accounts_and_passwords) == 0:
                    print("[NO ACCOUNTS STORED]")
                else:
                    print("These are the accounts currently stored here: ")
                    for username, (password, role) in accounts_and_passwords.items():
                        print("Username: \t%s\nPassword: \t%s" % (username, "*"*len(password)))
                        print("Role: \t\t%s\n" % role.title())
            case "4":
                print(choices)
            case "5":
                if login:
                    print("You are now entering UPVia as %s (%s)\n" % (username, role))
                    return username, role
                else:
                    print("[UNABLE TO PROCEED WITHOUT LOGIN]")
            case _:
                print("[INVALID OPTION]")

# =======================================================================================================================================================================================================

def get_ride(ride_id):
    rides_data = load_DB(REQUESTS)
    if ride_id in rides_data:
        return rides_data.get(str(ride_id))
    else:
        return None

def update_ride(ride_id, changes):
    rides_data = load_DB(REQUESTS)
    ride_id = str(ride_id)
    if ride_id in rides_data:
        rides_data[ride_id].update(changes)
    save_DB(REQUESTS, rides_data)

def clear_screen():
    sys.stdout.write("\033[H\033[2J")
    sys.stdout.flush()

def customer_mode():
    while True:
        print("\nChoose your mode from the following:\n1.Passenger\n2.Pabakal")
        customer = input("Enter either the number or text: ").lower().strip()
        match customer:
            case "1" | "passenger":
                return "passenger"
            case "2" | "pabakal":
                return "pabakal"
            case _:
                print("[INVALID] : Input was not in the choices")

# =======================================================================================================================================================================================================
# Passenger Functions 

def get_available_places(places, exclude):
    available = []
    for place in places:
        if place != exclude:
            available.append(place)
    return available

def pick_place(title, area, places):
    while True:
        print("\n%s: %s" % (title.upper(), area.upper()))
        for number, place in enumerate(places, start=1):
            print("%s | %s" % (number, place))
        print("0 | Back to areas")

        choice = input("Choose location of %s: " % title).strip()
        if choice == "0":
            return None
        if choice.isdigit() and 1 <= int(choice) <= len(places):
            return places[int(choice) - 1]
        print("[INVALID] : Place not in choices")

def passenger_prompt(title, exclude=None):
    while True:
        area_names = []
        for area, places in AREAS.items():
            if len(get_available_places(places, exclude)) > 0:
                area_names.append(area)

        print("\n%s AREAS AVAILABLE" % title.upper())
        for number, area in enumerate(area_names, start=1):
            print("%s | %s" % (number, area))

        choice = input("Choose area of %s: " % title).strip()
        if not choice.isdigit() or not (1 <= int(choice) <= len(area_names)):
            print("[INVALID] : Area not in choices")
            continue

        area = area_names[int(choice) - 1]
        places = get_available_places(AREAS[area], exclude)
        place = pick_place(title, area, places)
        if place is not None:
            return place

def wait_flow(ride_id):
    print("\nWaiting for a rider to accept ... Ctrl + C to cancel your request")
    last_status = "waiting"
    
    try:
        while True:
            ride = get_ride(str(ride_id))
            if ride is not None and ride["Status"] != last_status:
                last_status = ride["Status"]
                if last_status == "accepted":
                    print("\nYour ride/order was accepted by %s." % (ride["Rider"]))
                    print("Waiting for the ride to finish...")
                elif last_status == "waiting":
                    print("\nYour ride/order was cancelled. Looking for another rider...")
                elif last_status == "completed":
                    print("Your ride/order was completed! Have a nice day!")
                    return
            time.sleep(1)

    except KeyboardInterrupt:
        ride = get_ride(str(ride_id))
        if ride is not None and ride["Status"] == "waiting":
            update_ride(str(ride_id), {"Status": "cancelled"})
        print("\nRide/Order was cancelled.")
            
def live_passenger_flow():
    pick_up = passenger_prompt("Pick-up")
    drop_off = passenger_prompt("Drop-off", exclude=pick_up)
    print("Pick-up: %s\nDrop-off: %s" % (pick_up, drop_off))
    return pick_up, drop_off

# =======================================================================================================================================================================================================
# Rider Functions

def load_rides():
    rides = []
    for r in load_DB(REQUESTS).values():
        if (r["Mode"] == "passenger" or r["Mode"] == "pabakal") and r["Status"] == "waiting":
            rides.append(r)
    return rides

def show_rides(rides):
    clear_screen()
    print("\n===== UPVia: Rider Interface =====")
    if len(rides) == 0:
        print("No available rides.")
    for number, r in enumerate(rides, start = 1):
        if r["Mode"] == "passenger":
            print("%s. %s: %s -> %s" % (number, r["Name"], r["Pickup"], r["Dropoff"]))
        elif r["Mode"] == "pabakal":
            print("%s. %s: %.2fPHP" % (number, r["Name"], r["Total"]))
            for product, details in r["Order"].items():
                print("\t- %s (%dx)" % (product, details[0]))

    print("Enter a ride number (Ctrl + C to stop): ", end = "", flush = True)

def watch_rides(state, stop_event):
    last_modified = None
    shown_once = False

    while not stop_event.is_set():
        current_modified = None
        if REQUESTS.exists():
            current_modified = REQUESTS.stat().st_mtime_ns

        if current_modified != last_modified or not shown_once:
            last_modified = current_modified
            shown_once = True
            state["rides"] = load_rides()
            show_rides(state["rides"])
        time.sleep(1)

def take_ride(ride_id, rider_name):
    records = load_DB(REQUESTS)
    ride = records.get(str(ride_id))

    if ride is not None and ride["Status"] == "waiting":
        ride["Status"] = "accepted"
        ride["Rider"] = rider_name
        save_DB(REQUESTS, records)
        return True
    return False 

def rider_trip_prompt(ride):
    if ride["Mode"] == "passenger":
        print("\nRide accepted: %s | %s -> %s" % (ride["Name"], ride["Pickup"], ride["Dropoff"]))
    elif ride["Mode"] == "pabakal":
        print("\nRide accepted: %s | %.2fPHP" % (ride["Name"], ride["Total"]))

    while True:
        print("\n1.Finish\n2.Cancel")
        choice = input("Input: ").strip().title()

        match choice:
            case "1" | "Finish":
                update_ride(ride["id"], {"Status": "completed"})
                print("Ride completed.")
                return
            case "2" | "Cancel":
                update_ride(ride["id"], {"Status": "waiting", "Rider": None})
                print("Ride cancelled.")
                return
            case _:
                print("[INVALID] : Input was not in the choices")

def live_rider_flow(name):
    state = {"rides": []}
    stop_event = threading.Event()
    watcher = threading.Thread(target = watch_rides, args = (state,stop_event), daemon = True) 
    watcher.start()

    try:
        while True:
            choice = input().strip()
            if not choice.isdigit():
                print("[INVALID] : Enter a Number")
                print("Enter a ride number: ", end="", flush = True)
                continue

            index = int(choice) - 1
            rides = state["rides"]
            
            if 0 <= index < len(rides):
                ride = rides[index]
                if take_ride(ride["id"], name):
                    stop_event.set()
                    rider_trip_prompt(ride)                                                   
                    return ride
                print("[INVALID] : Ride was already taken")
            else: 
                print("[INVALID] : Ride not in the list.")
                print("Enter a ride number: ", end = "", flush = True)

    except KeyboardInterrupt:
        stop_event.set()
        print("\nStopped Searching")

# =======================================================================================================================================================================================================
# Pabakal
def pabakal_flow(grocery_stock, receipt_data, total):
    while True: 
        item_code = input("\nWhat do you want to buy ma'am/sir? (input done if done) ").title().strip()
        if item_code == "Done": 
            if len(receipt_data) == 0: 
                print("I don't appreciate window shoppers....")
                return None, None 
            else:
                print("\nYour total balance is %.2fPHP" % total)
                return total, receipt_data

        if item_code not in grocery_stock: 
            print("[ERROR]: Invalid Code")
            continue
        item = grocery_stock[item_code] 
        item_details = item[0] 
        if item[1] == 0: 
            print("[ERROR]: %s is Out of Stock" % item_details[0])
            continue

        amount = input("How much %s do you want to buy? " % item_details[0]) 
        try:
            amount = int(amount) 
            if amount <= 0: 
                print("[ERROR]: Must be above Zero")
                continue
            cost = bakal.buy_item(amount, item, item_details) 
        except ValueError: 
            print("[ERROR] Must input Integer")
            continue

        if cost != 0: 
            bakal.stock_print(grocery_stock) 
            total = bakal.receipt_update(amount, cost, item_details, receipt_data, total) 
            time.sleep(3) 
            bakal.receipt_printer(receipt_data, total)

# =======================================================================================================================================================================================================

def user_flow(name, role):
    print("======= Welcome to UPVia =======")
    if role == "rider":
        live_rider_flow(name)
    elif role == "customer":
        customer = customer_mode()
        records = load_DB(REQUESTS)
        id = len(records) + 1

        if customer == "passenger":
            pick_up, drop_off = live_passenger_flow()
            new_ride = {
                "id": id,
                "Name": name,
                "Mode": customer,
                "Pickup": pick_up,
                "Dropoff": drop_off,
                "Status": "waiting",
                "Rider": None
            }
            records[id] = new_ride

        elif customer == "pabakal":
            grocery_stock = load_DB(STOCK)
            receipt_data = {}
            total = 0

            bakal.stock_print(grocery_stock)
            total, receipt_data = pabakal_flow(grocery_stock, receipt_data, total)
            save_DB(STOCK, grocery_stock)

            bakal_order = {
                "id": id,
                "Name" : name,
                "Mode" : customer,
                "Order" : receipt_data,
                "Total" : total,
                "Status": "waiting",
                "Rider": None
            }
            records[id] = bakal_order
        save_DB(REQUESTS, records)
        wait_flow(str(id))
            

name, role = accounts_database(ACCOUNTS)
user_flow(name, role)