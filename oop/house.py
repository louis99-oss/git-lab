from .property import Property


class House(Property):
    def __init__(self, area, rooms, price, address, plot):
        super().__init__(area, rooms, price, address)
        self.plot = plot

    def __str__(self):
        return (f"Dom: {self.address}, {self.area} m2, "
                f"pokoje: {self.rooms}, działka: {self.plot} m2, "
                f"cena: {self.price} zł")
