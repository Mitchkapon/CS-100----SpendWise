# IMPORTS!!!

import time
import helpers

# OBJECTIVE 1: If purchases already exist in local JSON file, then append purchases. 
# Otherwise, initiate local file

# OBJECTIVE 2: Allow user to either enter tax in % or in $


# NOTE:
# "transactions.json" is the local JSON file.
# purchase_list is loaded when the main program starts.

def record_purchase(purchases):
    # Collects name of purchase
    purchase_name = input("Enter name of the purchase: ")

    # Collects amount of purchase (in $)
    amount = helpers.get_nonnegative_number("Enter purchase amount (in $): ")

    # Remove extra decimals
    amount = round(amount, 2)

    # Determine if tax is included and add it if needed
    amount = helpers.add_tax(amount)

    # NOTE: Streamlit has a date widget with a dropdown calendar.
    # It returns a date object; .isoformat() converts it to YYYY-MM-DD.
    purchase_date = helpers.get_purchase_date()

    # Collects category of purchase
    category = input("Enter purchase category: ")

    # Upon user request, the user adds description of purchase.
    # Otherwise, no purchase description added.
    purchase_description = helpers.get_purchase_description()

    # Turns purchase into a dictionary containing details about the purchase
    adding_purchase = {
        "Item name": purchase_name,
        "Amount": amount,
        "Date of Purchase": purchase_date,
        "Item Category": category,
        "Purchase Description": purchase_description
    }

    # Appends the above dictionary into master list of purchases.
    purchases.append(adding_purchase)


def display_purchases(purchases):
    print("\nSUMMARY:")

    if not purchases:
        print("No purchases recorded.\n")
        return

    for purchase in purchases:
        print(
            f"Item name: {purchase['Item name']}\n"
            f"Amount: ${purchase['Amount']:.2f}\n"
            f"Date of Purchase: {purchase['Date of Purchase']}\n"
            f"Item category: {purchase['Item Category']}\n"
            f"Purchase Description: {purchase['Purchase Description']}\n"
        )


def master_function():
    # Loads saved purchases, or starts an empty list if the file does not exist
    purchase_list = helpers.load_assignments()
    # Used while true, so user can continuously add purchases until they wanna see the summary
    while True:
        # MENU!!! Asks if user wants to add a purchase. 
        menu_choice = input("MENU:\n"
                            "1. Add a purchase\n"
                            "2. Display purchase summary\n"
                            "(Please enter either '1' or '2').\n"
                            )

        # If user wants to add a purchase (#1 in menu), ask all relevant details about purchase
        if menu_choice == "1":
            record_purchase(purchase_list)
            # Saves the purchase list into the local JSON file
            helpers.save_assignments(purchase_list)

        # If user decides to display purchases (#2 in Menu)
        elif menu_choice == "2":
            display_purchases(purchase_list)
            # Ends the program only if user chooses Menu option #2
            break

        # If user doesn't select a valid menu option, request for selection again.
        else:
            print("Invalid input. Try again.")
            time.sleep(2) 


# Displays the menu only when this file is run directly
if __name__ == "__main__":
    master_function()