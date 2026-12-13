def buy_item(amount, item, item_details): 
    if amount > item[1]: 
        print("[ERROR]: Not enough %s Stock" % (item_details[0]))
        return 0
    else:
        item[1] -= amount 
        cost = item_details[1]*amount
        return cost

def stock_print(grocery_stock): 
    print("\n\t~~~~~~~~~~GROCERY~STOCK~~~~~~~~~~")
    print("="*50)
    print("--CODE--|----ITEM-------|--PRICE--------|--STOCK--")
    print("="*50)

    for item_code, ((name, price), amount_left) in grocery_stock.items(): 
        print("~~ %s\t|   %s\t|  %.2fPHP\t|   %s \t" % (item_code, name, price, amount_left))
    print("_"*50)

def receipt_update(amount, cost, item_details, receipt_data, total): 
    product = item_details[0] 
    receipt_data.setdefault(product, [0,0]) 
    receipt_data[product][0] += amount 
    receipt_data[product][1] += cost 

    total += cost
    return total

def receipt_printer(receipt_data, total): 
    print("\n\t~~~~~~~~~~~~RECEIPT~~~~~~~~~~~~")
    print("="*50)
    print("----ITEM--------|--AMNT--|------SUB-TOTAL------")
    print("="*50)

    for name, (amount, sub_total) in receipt_data.items(): 
        print("     %s\t|  %s\t |\t%.2fPHP" % (name, amount, sub_total))
    print("_"*50)
    print("\t\t\t\tTOTAL: %.2fPHP" % total)
    print("="*50)
