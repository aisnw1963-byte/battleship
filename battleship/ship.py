from dataclasses import dataclass

from display import *

@dataclass
class Ship:
    def __init__(self, shape: dict[int, tuple[int, ...]], name: str = "Ship (*)"):
        self.name = name
        self.__shape = shape.copy()

    # Double-Under Methods
    def __str__(self):
        return f"Ship (\n" + \
            " " * 4 + f'name: {self.name.replace("(*)", repr(self))}\n' + \
            " " * 4 + f'shape: {self.get_shape_as_set(to_str=True)}\n' + \
            " " * 4 + f'endpoints: {self.endpoints[0]} : {self.endpoints[1]}\n' + \
            ")"

    # Copy & Return-Altered Methods
    def copy(self) -> "Ship": return copy(self)
    def with_name(self, name: str) -> "Ship": return Ship(self.shape, name=name)

    # Properties
    @property
    def shape(self) -> dict[int, tuple[int, ...]]: return self.__shape
    @property
    def endpoints(self): return (0, 0), (self.bounded_width - 1, self.bounded_height - 1)
    @property
    def bounded_width(self) -> int: return max(self.shape.keys()) + 1
    @property
    def bounded_height(self) -> int:
        a = 0
        for i in self.shape.values():
            if max(i) > a: a = max(i)
        return a + 1

    # Static Methods
    @staticmethod
    def rot(shape: dict[int, tuple[int, ...]], r: int) -> dict[int, tuple[int, ...]]:
        if r % 4 >= 2: shapeR = {-i: tuple(-j for j in reversed(J)) for i, J in reversed(shape.items())}
        if r % 2 == 1: shapeR = {-j: tuple(i for i in shape if j in shape[i]) for j in sorted(list({j for J in shape.values() for j in J}), reverse=True)}
        return shapeR

    # Statistics Methods
    def get_shape_as_set(self, to_str=False) -> list[tuple[int, int]] | str:
        A = []
        for i, J in self.shape.items():
            for j in J: A += [(i, j)]
        if to_str is True: return "{" + str(A)[1:-1] + "}"
        return A

    # Display
    def display(self) -> DisplayGrid:
        A = DisplayGrid(width=self.bounded_width, height=self.bounded_height)
        for i, J in self.shape.items():
            for j in J: A[i, j] = 2
        return A


# Ship Fast Functions
Ship.Simple = lambda n: Ship({0: (tuple(range(n)))}, name=f"{n}-Simple")

# Ships (I2, I3, T4, I4, I5, H6)
Ship.PatrolBoat = Ship.Simple(2).with_name("Patrol Boat")
Ship.Destroyer = Ship.Simple(3).with_name("Destroyer")
Ship.Submarine = Ship({0: (0, 1, 2), 1: (1,)}, name="Submarine")
Ship.Cruiser = Ship.Simple(4).with_name("Cruiser")
Ship.Battleship = Ship.Simple(5).with_name("Battleship")
Ship.AircraftCarrier = Ship({0: (1, 2, 3), 1: (0, 1, 2)}, name="Aircraft Carrier")


class MShip:
    Simple = Ship.Simple
    PatrolBoat = Ship.PatrolBoat
    Destroyer = Ship.Destroyer
    Submarine = Ship.Submarine
    Cruiser = Ship.Cruiser
    Battleship = Ship.Battleship
    AircraftCarrier = Ship.AircraftCarrier


class ShipTransformation:
    def __init__(self, ship: Ship, translation: tuple[int, int] = (0, 0), rotation: tuple[int, tuple[int, int]] | int = (0, (0, 0))):
        self.__ship = ship
        self.__translation = (0, 0)
        self.__rotation = 0
        self.__T = ship.shape.copy()

        if isinstance(rotation, int): self.rotate(rotation)
        else: self.rotate(*rotation)
        self.translate(*translation)

    # Double-Under Methods
    def __str__(self):
        return f"ShipTransformation (\n" + \
            " " * 4 + f'ship: {self.ship.name.replace("(*)", repr(self.ship))}\n' + \
            " " * 4 + f'translation: {self.__translation}\n' + \
            " " * 4 + f'rotation: {self.__rotation}\n' + \
            "\n" + \
            " " * 4 + f'-> {self.get_shape_as_set(to_str=True)}\n' + \
            ")"

    # Copy & Return-Altered Methods
    def copy(self) -> "ShipTransformation": return copy(self)

    # Properties
    @property
    def ship(self) -> Ship: return self.__ship
    @property
    def translation(self) -> tuple[int, int]: return self.__translation
    @property
    def rotation(self) -> int: return self.__rotation
    @property
    def T(self) -> dict[int, tuple]: return self.__T

    @property
    def endpoints(self) -> tuple | tuple[int]:
        P = list(map(list, self.__ship.endpoints))

        if self.__rotation >= 2:
            for p in P: p[0], p[1] = -p[0], -p[1]
        if self.rotation % 2 == 1:
            for p in P: p[0], p[1] = -p[1], p[0]

        if (self.__translation != (0, 0)):
            for p in P: p[0], p[1] = p[0] + self.__translation[0], p[1] + self.__translation[1]

        return tuple(map(tuple, P))

    def cartesian(self, collapse_intervals=False) -> tuple[list[int], list[int]] | tuple:
        x0, y0, x1, y1 = self.endpoints[0] + self.endpoints[1]
        if x0 > x1: x0, x1 = x1, x0
        if y0 > y1: y0, y1 = y1, y0

        X, Y = [x0, x1], [y0, y1]
        if collapse_intervals is True: X, Y = {x0} if x0 == x1 else X, {y0} if y0 == y1 else Y
        return X, Y

    # Manipulation Methods
    def translate(self, dx: int = 0, dy: int = 0):
        if dx == dy == 0: return

        if dy != 0:
            for i, J in self.__T.items():
                self.__T[i] = tuple(j + dy for j in J)
        if dx != 0: self.__T = {i + dx: J for i, J in self.__T.items()}

        T = self.__translation
        self.__translation = (T[0] + dx, T[1] + dy)

    def rotate(self, r: int = 0, o: tuple[int, int] = (0, 0)):
        if r % 4 == 0: return

        self.translate(-o[0], -o[1])
        T = self.translation

        if r % 4 >= 2:
            self.__T = Ship.rot(self.__T, 2)
            self.__translation = (-T[0], -T[1])
        if r % 2 == 1:
            self.__T = Ship.rot(self.__T, 1)
            self.__translation = (-T[1], T[0])

        self.translate(*o)
        self.__rotation += r

    # Statistics Methods
    def get_shape_as_set(self, to_str=False) -> list[tuple[int, int]] | str:
        A = []
        for i, J in self.__T.items():
            for j in J: A += [(i, j)]
        if to_str is True: return "{" + str(A)[1:-1] + "}"
        return A

    # Display
    def display(self):
        return


if __name__ == "__main__":
    MyShip = ShipTransformation(Ship.PatrolBoat)

    print(*MyShip.cartesian(), sep=" × ")
    for _ in range(8):
        MyShip.rotate(1)
        print(*MyShip.cartesian(), sep=" × ")
