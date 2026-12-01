from _errors import returnerror, MSetupError, MMatchError

from ship import *


_E = MSetupError
_E2 = MMatchError

Tuple = list | tuple | dict
Set = Tuple | set


class Board:
    __M = {
        0: MShip.PatrolBoat, 1: MShip.Destroyer, 2: MShip.Submarine, 3: MShip.Cruiser, 4: MShip.Battleship, 5: MShip.AircraftCarrier
    }

    def __init__(self, width: int = 10, height: int = 10, ships: dict[ShipTransformation, dict] = None, hits: list[tuple[int, int]] = None, display: DisplayGrid = None, name: str = "Board (*)"):
        self.name = name
        self.__width = width
        self.__height = height
        self.__ships = deepcopy(ships) if ships is not None else {}
        self.__hits = hits if hits is not None else []
        self.__display = deepcopy(display) if display else DisplayGrid(width=width, height=height)

    # Double-Under Methods
    def __str__(self):
        A0, A = self.__display.M, ""
        for j in range(self.__height):
            A += " " * 8 + f"[{A0[j][0]:>2}"
            for i in range(1, self.__width): A += f", {A0[j][i]:>2}"
            A += "],\n" if j < self.__height - 1 else "]"

        return f"Board (\n" + \
            " " * 4 + f'name: {self.name.replace("(*)", repr(self))}\n' + \
            " " * 4 + f'dimensions: {self.__width} × {self.__height}\n' + \
            "\n" + \
            " " * 4 + f'-> ≅Matrix ([\n{A}\n' + " " * 4 + "])\n" + \
            ")"

    # Copy & Return-Altered Methods
    def copy(self) -> "Board": return deepcopy(self)
    def with_name(self, name: str) -> "Board": return Board(self.width, self.height, ships=self.__ships, hits=self.__hits, display=self.__display, name=name)

    # Properties
    @property
    def width(self) -> int: return self.__width
    @property
    def height(self) -> int: return self.__height
    @property
    def ships(self, to_list=False) -> dict[ShipTransformation, dict] | list[ShipTransformation]: return self.__ships if to_list is False else list(self.__ships)

    def display(self) -> DisplayGrid: return self.__display

    # Display
    def updateDisplay(self):
        self.__display.reset()
        # set up ships onto display
        for p in self.__hits: self.__display[p] = 7
        for ship in self.__ships:
            for p in ship.get_shape_as_set():
                self.__display[p] = 2 * 8 + next(k for k, v in Board.__M.items() if v == ship.ship)
                if p in self.__hits:
                    if self.shipIsSunken(ship): self.__display[p] -= 8
                    else: self.__display[p] += 8

    # Finding
    def findShipByIndex(self, i: int) -> ShipTransformation | None: return None if not (0 <= i < len(self.__ships) and isinstance(i, int)) else tuple(self.__ships)[i]

    def findShipByCell(self, x: int, y: int) -> ShipTransformation | None:
        if not (0 <= x < self.__width and 0 <= y < self.__height): return None
        p = (x, y)
        for A in self.__ships:
            for q in A.get_shape_as_set():
                if p == q: return A
        return None

    def findShipsByType(self, ship: Ship) -> list[ShipTransformation] | tuple:
        shipTs = []
        for shipT in self.__ships:
            if shipT.ship == ship: shipTs += [shipT]
        return shipTs

    # Game: Setup
    def isReady(self) -> bool:
        for A in (MShip.PatrolBoat, MShip.Destroyer, MShip.Submarine, MShip.Cruiser, MShip.Battleship, MShip.AircraftCarrier):
            if self.ships.count(A) != 1: return False
        return True

    def isValidPlacement(self, ship: ShipTransformation, yield_error=False) -> bool | (None | Exception):
        # check if ship is within bounds
        A = []
        for x in ship.T:
            if not (0 <= x < self.__width):
                for y in ship.T[x]: A += [(x, y)]
            for y in ship.T[x]:
                if not (0 <= y < self.__height): A += [(x, y)]
        if len(A) != 0: return _E.ShipOutOfBoundsError(
            f"exists p in ship: p not in ([0, {self.__width - 1}] × [0, {self.__height - 1}]); " +
            f"{{all p in ship: p not in [0, {self.__width - 1}] × [0, {self.__height - 1}]}} == {{{str(A)[1:-1]}}}",
            ship, A
        ) if yield_error is True else False

        # check if ship doesn't collide with others
        A1 = {}
        for B in self.__ships:
            P, Q = ship.get_shape_as_set(), B.get_shape_as_set()
            for p in P:
                for q in Q:
                    if p == q:
                        if B not in A1:
                            A1[B] = [p]
                        else:
                            A1[B] += [p]
        A2 = {a.ship.name: b for a, b in A1.items()}
        if len(A1) != 0: return _E.CollisionError(
            "exists p in ship: p in X in self.ships; " +
            f"{{all p in ship: p in X in self.ships}} == {str(A2).replace('[(', '{(').replace(')]', ')}')}",
            ship, A1
        ) if yield_error is True else False

        return None if yield_error is True else True

    # Game: Match
    def cellIsHit(self, x: int, y: int) -> bool: return (x, y) in self.__hits

    def cellIsAHit(self, x: int, y: int, to_bool=False) -> (ShipTransformation | None) | bool:
        p = (x, y)
        if not self.cellIsHit(*p): return None if to_bool is False else False
        if (ship := self.findShipByCell(*p)) is not None: return ship if to_bool is False else True
        return None if to_bool is False else False

    def cellIsASinkage(self, x: int, y: int) -> bool: return self.shipIsSunken(ship) if (ship := self.findShipByCell(x, y)) is not None else False
    def cellIsAMiss(self, x: int, y: int) -> bool: return self.cellIsAHit(x, y, to_bool=True)

    def shipIsHit(self, ship: ShipTransformation) -> bool: return len(self.ships[ship]["cellsHit"]) != 0
    def shipIsSunken(self, ship: ShipTransformation) -> bool: return self.__ships[ship]["isSunken"]

    # Game: Match (Update)
    def shipWillSink(self, ship: ShipTransformation) -> bool: return sorted(self.ships[ship]["cellsHit"]) == sorted(ship.get_shape_as_set())

    # Game Actions: Setup
    @returnerror(_E.SetupError)
    def placeShip(self, ship: ShipTransformation) -> None | Exception:
        if b := self.isValidPlacement(ship, yield_error=True) is not None: raise b
        self.__ships |= {ship: {"cellsHit": [], "isSunken": False}}
        self.updateDisplay()

    @returnerror(KeyError)
    def removeShip(self, ship: ShipTransformation) -> ShipTransformation | Exception:
        self.__ships.pop(ship)
        self.updateDisplay()
        return ship

    # Game Actions: Match
    @returnerror(_E2.MatchError)
    def hitCell(self, x: int, y: int) -> bool | Exception:
        p = (x, y)
        if self.cellIsHit(*p) is True: raise _E2.AlreadyHitError
        self.__hits += [p]

        if (ship := self.cellIsAHit(*p)) is not None:
            self.ships[ship]["cellsHit"] += [p]
            self.__display[p] += 8

            if self.shipWillSink(ship):
                self.ships[ship]["isSunken"] = True
                for q in ship.get_shape_as_set(): self.__display[q] -= 16
            return True

        self.__display[p] = 7
        return False


class ExampleBoards:

    @staticmethod
    def A0():
        MyBoard = Board()

        PatrolBoat = ShipTransformation(MShip.PatrolBoat, (2, 3))
        Destroyer = ShipTransformation(MShip.Destroyer)
        Submarine = ShipTransformation(MShip.Submarine, (4, 1))
        Cruiser = ShipTransformation(MShip.Cruiser, (9, 8), 1)
        Battleship = ShipTransformation(MShip.Battleship, (0, 9), 3)
        AircraftCarrier = ShipTransformation(MShip.AircraftCarrier, (8, 0))

        for A in (PatrolBoat, Destroyer, Submarine, Cruiser, Battleship, AircraftCarrier):
            MyBoard.placeShip(A)

        return MyBoard


if __name__ == "__main__":
    from display import withErrorColor

    Board0 = ExampleBoards.A0()
    Board0.placeShip(ShipTransformation(MShip.PatrolBoat, (5, 6), 3))

    shipAbbr = {"2": MShip.PatrolBoat, "3": MShip.Destroyer, "T": MShip.Submarine, "4": MShip.Cruiser, "5": MShip.Battleship, "H": MShip.AircraftCarrier}
    def eval_ship(x: str) -> Ship | None:  # "^" symbol if interpreted as a ship type
        if i in ("", "^"):
            print(withErrorColor(">>> Ship abbreviation is empty: ") + "^" + withErrorColor(" <"))
            return None
        if x[0] == "^": x = x[1:]
        if x not in shipAbbr:
            print(withErrorColor(f">>> Invalid ship abbreviation: ") + "^" + withErrorColor(f"{x}"))
            return None
        return shipAbbr[x]

    def eval_enum(i: str) -> int | None:  # "#" symbol
        if i in ("", "#"):
            print(withErrorColor(">>> Number is empty: ") + "#" + withErrorColor(" <"))
            return None
        i = i[1:] if i[0] == "#" else i
        try: return int(i)
        except ValueError:
            print(withErrorColor(">>> Invalid number: ") + "#" + withErrorColor(i))
            return None

    def wrongcframetypemessage(cframe: str) -> None:
        print(withErrorColor(">>> Given C-Frame is not the right type: ") + cframe)
        return None
    def eval_cframe(cframe: str, m="&a") -> Tuple | None:  # "%" symbol
        a = "%%" if cframe[:2] == "%%" else "%"
        if cframe in ("", "%", "%%"):
            print(withErrorColor(">>> C-Frame is empty: ") + a + withErrorColor(" <"))
            return None
        cframe = cframe.lstrip("%")

        m = [2, 3, 4] if m == "&a" and a == "%" else m
        m = [m] if not isinstance(m, Set) and m != "&a" else m
        cframe = cframe if cframe[0] != "%" else cframe[1:]

        c = ","  if "," in cframe else ""
        cframeS = list(cframe) if "," not in cframe else cframe.split(",")
        try:
            cframeI = list(map(int, cframeS))

            if a == "%%":
                if (l := len(cframeI)) is not None and m != "&a":
                    m = int(m[0])
                    if l // 2 < m: return wrongcframetypemessage("%%" + withErrorColor(cframe))
                    if l > 2 * m: print(withErrorColor("Redundant characters: ", i=3) + a + c.join(cframe[:2 * m]) + withErrorColor(c + c.join(cframe[2 * m:]), i=3))
                    return [tuple(cframeI[i: i + 2]) for i in range(0, 2 * m, 2)]
                else:
                    if l % 2 != 0:
                        print(withErrorColor(">>> Invalid C-Frame: ") + a + c.join(cframe[:l - 1]) + withErrorColor(c + cframe[-1]))
                        return None
                    return [tuple(cframeI[i : i + 2]) for i in range(0, l, 2)]

            n = 4
            if 4 not in m:
                n -= 1
                if 3 not in m:
                    n -= 1
            if len(cframe[n:]) != 0: print(withErrorColor("Redundant characters: ", i=3) + a + c.join(cframe[:n]) + withErrorColor(c + c.join(cframe[n:]), i=3))
            cframe = cframe[:n]

            if (l := len(cframe)) == 2:
                if 2 not in m: return wrongcframetypemessage("%" + withErrorColor(cframe))
                return tuple(cframe)  # C-Frame is a 2-Vector
            elif l == 3:
                if 3 not in m: return wrongcframetypemessage("%" + withErrorColor(cframe))
                return [tuple(cframe[:2]), cframe[2]]  # C-Frame is an anchor-and-pivot

            # C-Frame is a 2-Vector pair
            if cframe[0] > cframe[1]: cframe[0], cframe[1] = cframe[1], cframe[0]
            if cframe[2] > cframe[3]: cframe[2], cframe[3] = cframe[3], cframe[2]
            return [list(cframe[:2]), list(cframe[2:])]
        except ValueError:
            print(withErrorColor(">>> Invalid C-Frame: ") + a + withErrorColor(cframe))
            return None

    print(eval_cframe("%%12345678", 4))

    def placeShip(ship: str = None):
        if ship is None:
            print(withErrorColor(">>> Missing argument 0. ") + "Format: (##14) '/placeShip <ship> <cframe>'")
        print(">>> aaa")

    def removeShip(ship: str = None):
        if ship in (None, ""):
            print(withErrorColor(">>> Missing argument 0. ") + "Format: (##15) '/removeShip <ship>'")
            return

        def A(reference: str) -> ShipTransformation | str | None:
            if reference[0] == "#": # -> refer by index
                enum = eval_enum(reference)
                if (ship := Board0.findShipByIndex(enum)) is not None: return ship
                return withErrorColor(f">>> Number out of range: ") + "#" + withErrorColor(f"{enum}")
            elif reference[0] == "^": # -> refer by abbreviation
                a = reference.split("&")
                if (ship := eval_ship(abbr := a[0])) is None: return None
                else:
                    if (shipTs := Board0.findShipsByType(ship)) is not None:
                        if len(shipTs) == 0: return withErrorColor(f">>> No ships found with type: ({abbr}) {ship.name}")
                        if len(shipTs) == 1: return shipTs[0]

                        if len(a) == 1 or a[1] == "":
                            print(f">> There are multiple ships with type {ship.name}; pick one.")
                            for i, shipT in enumerate(shipTs):
                                X, Y = shipT.cartesian(collapse_intervals=True)
                                print(" " * 7 + f"{i} -> {shipT.ship.name} in {X} × {Y}")
                            print(" " * 7 + "(-> Cancel)")

                            i = input("[User] ")
                            try:
                                i = int(i)
                                if not (0 <= i < len(shipTs)): return f">>> Cancelled action: '{i}'"
                                return shipTs[i]
                            except ValueError:
                                return f">>> Cancelled action: {i!r}"

                        else:
                            if a[1] == "a": return shipTs[0]

                        if (q := a[1])[0] == "%":
                            cframe = eval_cframe(q, m=2)
                            print("q")


            return f">>> Invalid argument 0: {reference!r}"

        if isinstance((ship := A(ship)), ShipTransformation):
            X, Y = ship.cartesian(collapse_intervals=True)
            print(f">> You are attempting to remove {ship.ship.name} in {X} × {Y}; do you proceed?")
            print(" " * 7 + '0 -> "No."')
            print(" " * 7 + '1 -> "Yes."')
            print(" " * 7 + '(-> "No.")')

            if (b := input("[User] ").strip()) == "1":
                Board0.removeShip(ship)
                print(f">>> Removed {ship.ship.name} in {X} × {Y}.")
                return

            print(f">>> Cancelled action: {0 if b == "0" else b!r}")

        elif ship is not None: print(ship)

    CMDS = {
        14: placeShip,
        15: removeShip,
    }

    """
    print(Board0.display(), "", sep="\n")
    while True:
        cmdA = input("[User] ")

        if cmdA in ("/stop", "&&0"):
            print(">>> Stopped terminal. (&&0)")
            break

        cmd, *args = cmdA.split()
        if cmd[:2] == "##":
            print("> Called command by enumeration.")
            if (a := int(cmd[2:])) in CMDS: CMDS[a](*args)
            else: print(f">>> Invalid number: {cmd}")

        else: print(f">>> Invalid command: {cmdA!r}")

        print("", Board0.display(), "", sep="\n")
    """
