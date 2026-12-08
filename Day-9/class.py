class student:
    def __init__(self, name, id) -> None:
        self.name = name
        self.id = id
    def __privateDisplay(self):
        print(f"Student {self.id}-{self.name}")
    def display(self):
        self.__privateDisplay()

s1 =  student("Jones", 311323453553)
s1.display()