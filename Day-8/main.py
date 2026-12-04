print("Hello World")

#list itu kayak array bisa diubah, tuple dan frozen set gabisa diubah, set bisa set sama tuple boleh duplikat, dan berurutan kalo frozen set sama set gaboleh duplikat\


fruits = ["Mangga", "Apel", "Stroberi"]
fruits.insert(1, 'Pisang')
fruits.remove('Apel')
fruits.pop()
fruits.sort()
print(fruits)

#contoh program
amt = input("Amount: ")
interest = input("Interest: ")
savings = int(amt) * float(interest)/100
print("Savings: " + str(savings))