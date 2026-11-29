from .property import Property


class Flat(Property):
    def __init__(self, area, rooms, price, address, floor):
        super().__init__(area, rooms, price, address)
        self.floor = floor

    def __str__(self):
        return (f"Mieszkanie: {self.address}, {self.area} m2, "
                f"pokoje: {self.rooms}, piętro: {self.floor}, "
                f"cena: {self.price} zł")
