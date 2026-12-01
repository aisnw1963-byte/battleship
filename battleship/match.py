from board import Board
from display import DisplayMethod

class Match:
    def __init__(self, player0: str = "Player 0", player1: str = "Player 1"):
        self.player0 = player0
        self.__board0 = Board()
        self.player1 = player1
        self.__board1 = Board()

        self.__currentTurn = 0

    # Properties
    @property
    def board0(self): return self.__board0
    @property
    def board1(self): return self.__board1

    # Display
    def display(self, playerView: int | None = None) -> str: return DisplayMethod.dualDisplay(self.__board0.display().view(asOpponent=playerView == 0, to_iter=True), self.__board1.display().view(asOpponent=playerView == 1, to_iter=True))

    # Game Actions
    def advanceTurn(self):
        self.__currentTurn = (self.__currentTurn + 1) % 2


if __name__ == "__main__":
    Match0 = Match()

    print(Match0.display())
