class phoneBook:
    def __init__(self) -> None:
        self.contacts = {}

    def addContact(self, name, email, phoneNumber):
        self.contacts[name] = {
            "E-mail" : email,
            "Phone Number" : phoneNumber
        }
    def __displayData(self):
        with open('phonebook.txt') as f:
            for line in f:
                print(line.rstrip())
    def storeData(self):
        with open('phonebook.txt', 'a') as f:
            for name, info, in self.contacts.items():
                f.write(f"Name: {name}\n")
                f.write(f"E-mail: {info['E-mail']}\n")
                f.write(f"Phone: {info['Phone Number']}\n")
                f.write("\n")
    def display(self):
        self.__displayData()

book = phoneBook()

while True:
    name = input("Please input your name: ")
    email = input("Please input your email: ")
    phone = input("Please input your phone number: ")
    choice = input("Again? (Y/N): ")
    book.addContact(name, email, phone)
  
    if choice == 'N' or choice == 'n':
        book.storeData()
        choice2 = input("Do you want to display the data? (Y/N): ")

        if choice2 == 'Y' or choice2 == 'y':
            print("\n=== PHONEBOOK DATA DISPLAY ===\n")
            book.display()
            break
        else: 
            break