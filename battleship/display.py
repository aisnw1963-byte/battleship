from collections.abc import Iterable, Iterator
from copy import copy, deepcopy

class RGB:
    white = (255, 255, 255)
    gray = lambda x: (x, x, x)
    black = (0, 0, 0)

    red = (255, 0, 0)


def color(text, rgb=RGB.white):
    r, g, b = map(int, rgb)
    return f"\033[38;2;{r};{g};{b}m{text}\033[0m"

def withErrorColor(text, i=1):
    return f"\033[3{i}m{text}\033[0m"


class DisplayGrid:
    # int to chr map
    __M = {
        0: color("·", RGB.gray(80)),
        1: color("●", RGB.black),
        2: color("●", RGB.white),
        3: color("●", RGB.red),
        7: "◌",

        8: "2", 9: "3", 10: "T", 11: "4", 12: "5", 13: "H"
    }
    for i in range(8, 14):
        __M[i + 8] = color(__M[i], RGB.white)
        __M[i + 16] = color(__M[i], RGB.red)
        __M[i] = color(__M[i], RGB.black)

    def __init__(self, width: int = 5, height: int = 5, grid: list[list[int]] | None = None, x0: int = 0, y0: int = 0):
        if grid is not None:
            # check: grid
            if not isinstance(grid, list | tuple | dict): raise TypeError(f"grid not in (list, tuple, dict); grid = {grid!r}")
            if len(grid) == 0: raise ValueError("#grid == 0")
            if not isinstance(grid[0], list | tuple | dict): raise TypeError(f"type(grid[0]) not in (list, tuple, dict); grid[0] = {grid[0]!r}")
            if len(grid[0]) == 0: raise ValueError("#grid[0] == 0")

            for i, r in enumerate(grid):
                if not isinstance(r, list | tuple | dict): raise TypeError(f"exists r in grid: type(r) not in (list, tuple, dict); grid[{i}] = {grid[i]!r}")
                if len(r) != len(grid[0]): raise ValueError(f"exists r in grid: #r != #grid[0]; #grid[0] == {len(grid[0])}, #grid[{i}] == {len(r)}")

            self.__grid = list(map(list, list(grid)))

        else:
            # check: TypeError
            if not isinstance(width, int | float): raise TypeError(f"width not in setR: width = {width!r}")
            if not isinstance(height, int | float): raise TypeError(f"height not in setR: height = {height!r}")
            # check: ValueError
            if width % 1 != 0 or width <= 0: raise ValueError(f"width not in setN \\ {{0}}; width = {width}")
            if height % 1 != 0 or height <= 0: raise ValueError(f"height not in setN \\ {{0}}; height = {height}")

            self.__grid = [[0] * int(width) for _ in range(int(height))]

        # TypeError
        if not isinstance(x0, int | float): raise TypeError(f"x0 not in setR: x0 = {x0!r}")
        if not isinstance(y0, int | float): raise TypeError(f"y0 not in setR: y0 = {y0!r}")
        # ValueError
        if x0 % 1 != 0: raise ValueError(f"x0 not in setZ; x0 = {x0}")
        if y0 % 1 != 0: raise ValueError(f"y0 not in setZ; y0 = {y0}")
        # NotImplementedError
        if x0 < -99 or x0 + self.width - 1 > 99: raise NotImplementedError(f"x0 < -99 || xmax > 99; x0 = {x0}, xmax == {x0 + self.width - 1}")

        self.x0 = int(x0)
        self.y0 = int(y0)

    # Double-Under Methods
    def __getitem__(self, p): return self.__grid[-p[1] - 1 - self.y0][p[0] - self.x0]
    def __setitem__(self, p, x): self.__grid[-p[1] - 1 + self.y0][p[0] - self.x0] = x

    def __iter(self, asOpponent=False) -> iter:
        # check if there are invalid cells
        for i, X in enumerate(self.__grid):
            for j, x in enumerate(X):
                if x not in DisplayGrid.__M: raise IndexError(f"exists x in self.M: x not in DisplayGrid.__M; self[{j + self.x0}, {self.height - i - 1 + self.y0}] = {x!r}")

        A = self.__grid.copy()
        # change the display if shown as an opponent board
        if asOpponent is True:
            for i in range(self.width):
                for j in range(self.height):
                    if A[i][j] >= 16:
                        if A[i][j] // 8 == 2: A[i][j] = 0
                        else: A[i][j] = A[i][j] // 8

        grid, n = [""], max(len(str(self.y0)), len(str(self.y0 + self.height - 1)))
        for i in range(self.height):
            grid[-1] += f"{self.height - i - 1 + self.y0:={n}}"
            for j in range(self.width): grid[-1] += "  " + DisplayGrid.__M[A[i][j]]
            grid += [""]
        grid[-1] += " " * (n - 1) + "×"
        for i in range(self.width): grid[-1] += f"{i + self.x0:=3}"
        return iter(grid)

    def __iter__(self) -> str: return self.__iter()
    def __str__(self) -> str: return "\n".join(iter(self))

    # Copy & Return-Altered Methods
    def copy(self) -> "DisplayGrid": return deepcopy(self)

    # Properties
    @property
    def M(self) -> list[list[int]]: return self.__grid
    @property
    def width(self) -> int: return len(self.__grid[0])
    @property
    def height(self) -> int: return len(self.__grid)

    # Manipulation Methods
    def reset(self):
        self.__grid = [[0] * self.width for _ in range(self.height)]

    def shift(self, dx=0, dy=0):
        if dx % 1 != 0: raise ValueError(f"x0 not in setZ; dx = {dx}")
        if dy % 1 != 0: raise ValueError(f"y0 not in setZ; dy = {dy}")

        self.x0 += int(dx)
        self.y0 += int(dy)

    def setitem(self, p: tuple[int, int], x: int = 0):
        if not isinstance(p, tuple | list | dict) or len(p) != 2: raise TypeError(f"p !≅ q in setZ ×× 2; p = {p!r}")
        for i, u in enumerate(p):
            if not isinstance(u, int | float): raise TypeError(f"p !≅ q in setZ ** 2; p = {p!r}")
            if u % 1 != 0:
                if i == 0: raise TypeError(f"p !≅ q in setZ ×× 2; p = {p!r}")
                if i == 1: raise TypeError(f"p !≅ q in setZ ×× 2; p = {p!r}")

        if not (self.x0 <= p[0] <= self.x0 + self.width - 1): raise IndexError(f"!(x0 <= p[0] <= xmax); p = {p!r}, x0 = {self.x0}, xmax = {self.x0 + self.width - 1}")
        if not (self.y0 <= p[1] <= self.y0 + self.height - 1): raise IndexError(f"!(y0 <= p[1] <= ymax); p = {p!r}, y0 = {self.y0}, ymax = {self.y0 + self.height - 1}")
        if x not in DisplayGrid.__M: raise IndexError(f"x not in DisplayGrid.__M; x = {x!r}")

        self[tuple(map(int, p))] = x

    # Game: Setup & Match
    def view(self, asOpponent=False, to_iter=False) -> str | Iterator[str]:
        A = self.__iter(asOpponent=asOpponent)
        if to_iter is True: return A
        return "\n".join(A)

    def viewAsOpponent(self, to_iter=False) -> str | Iterator[str]: return self.view(asOpponent=True, to_iter=to_iter)



class DisplayMethod:
    @staticmethod
    def dualDisplay(A: DisplayGrid | Iterable[str], B: DisplayGrid | Iterable[str]) -> str:
        # allows display methods from other classes
        if not isinstance(A, DisplayGrid | Iterable): A = A.display()
        if not isinstance(B, DisplayGrid | Iterable): B = B.display()

        iterA, iterB, grid = iter(A), iter(B), ""
        grid += next(iterA) + " " * 5 + next(iterB)
        for a in iterA: grid += "\n" + a + " " * 5 + next(iterB)
        return grid


if __name__ == "__main__":
    from board import ExampleBoards

    MyBoard = ExampleBoards.A0()

    A, B = MyBoard.with_name("Board A"), MyBoard.with_name("Board B")

    A.hitCell(2, 4)
    A.hitCell(9, 1)

    B.hitCell(2, 3)
    B.hitCell(9, 2)

    MyDisplay = DisplayMethod.dualDisplay(A, B.display().viewAsOpponent(to_iter=True))

    print(",".split(","))
