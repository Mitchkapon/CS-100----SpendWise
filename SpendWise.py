# IMPORTS!!!

# Import time for delayed program responses
import time

# Import JSON for local file-saving
import json

# Expense management with saved history. Users will record purchases with
# an amount, date, category selected from a dropdown, and optional description. 
# They will be able to edit entries, confirm deletions, and filter their history by date and category. 
# For prices entered before tax, users may apply a configurable tax percentage and preview the total; 
# amounts already including tax will not be taxed again. 
# The program will validate entries and save transactions and settings in a local JSON file 
# so they remain available between sessions.

# Objective: save transactions in a local JSON file

# NOTE:
# Variable "purchase_list" is a global variable of the transactions
# "transactions.json" is the local JSON file

# Initiate local JSON file with an empty list []
def initiate_local_file(filename="transactions.json"):
    with open (filename, "w") as file:
        file.write("[]")


# Function that loads assignments from external json file. 
def load_assignments(filename="transactions.json"):
    with open (filename, "r") as file:
        # Loads the json-formatted purchases into a global variable called purchase_list
        purchase_list = json.load(file)
        return purchase_list

def save_assignments(list, filename="transactions.json"):
    with open (filename, "w") as file:
        # Saves purchases into the local JSON file. Indent for readability
        json.dump(list, file, indent=4)


# Gets purchase details from the user, and appends it to master list of purchase.
def record_purchase(purchases):
    # Collects name of purchase
    purchase_name = input("Enter name of the purchase: ")
    
    # Collects amount of purchase (in $)
    amount = float(input("Enter purchase amount (in $): "))

    while True:
        tax_amount = input("Does the amount listed above already include tax? (y/n): ")
        if tax_amount.lower() == "y":
            print("No tax added.")
            time.sleep(1)
            break
        elif tax_amount.lower() == "n":
            tax_amount = float(input("Enter tax amount (in $): "))
            amount += tax_amount
            print(f"Item tax of ${tax_amount} has been added to total.")
            time.sleep(1)
            break
        else:
            print("Invalid input. Please type 'y' or 'n' ")
            time.sleep(2)


    # NOTE: I looked at streamlit documentation and they have a date widget, where user can enter the date through a dropdown calendar. 
    # The date widget will return a string in YYYY-MM-DD format. Just something to know for later.
    purchase_date = input("Enter purchase date (YYYY-MM-DD): ")

    # Collects category of purchase
    category = input("Enter purchase category: ")

    # Upon user request, the user adds description of purchase. Otherwise, no purchase description added
    while True:
        purchase_description = input("Do you want to add a purchase description? (y/n): ")
        if purchase_description.lower() == "y":
            purchase_description = input("Enter purchase description here: ")
            print("Purchase description added.")
            time.sleep(1.5)
            break
        elif purchase_description.lower() == "n":
            print("No description added to purchase.")
            time.sleep(2)
            break
        else:
            print("Invalid input. Please type 'y' or 'n' ")
            time.sleep(3)


    # Turns purchase into a dictionary containing details about the purchase
    adding_purchase = {"Item name": purchase_name,
            "Amount": amount,
            "Date of Purchase": purchase_date,
            "Item Category": category,
            "Purchase Description": purchase_description}

    # Appends the above dictionary into master list of purchases.
    purchase_list.append(adding_purchase)


def display_purchases(purchases):
    print("\nSUMMARY:")
    for purchase in purchases:
        print(f"""
Item name: {purchase["Item name"]}.
Amount: {purchase["Amount"]}.
Date of Purchase: {purchase["Date of Purchase"]}.
Item category: {purchase["Item Category"]}
Purchase Description: {purchase["Purchase Description"]}
""")




def master_function():

    # Used while true, so user can continuously add purchases until they wanna see the summary
    while True:
        # MENU!!! Asks if user wants to add a purchase. 
        menu_choice = input("""MENU:
1. Add a purchase
2. Display purchase summary
(Please enter either '1' or '2').
""")

        # If user wants to add a purchase (#1 in menu), ask all relevant details about purchase
        if menu_choice == "1":
            record_purchase(purchase_list)
            # Saves the purchase list into the local JSON file
            save_assignments(purchase_list)

        # If user decides to display purchases (#2 in Menu)
        elif menu_choice == "2":
            display_purchases(purchase_list)
            # Ends the program only if user chooses Menu option #2
            break

        # If user doesn't select a valid menu option, request for selection again.
        else:
            print("Invalid input. Try again.")
            time.sleep(2) 


# Initiates local file
initiate_local_file()

# Initiates list of purchases
purchase_list = load_assignments()

# Displays the menu
master_function()





















