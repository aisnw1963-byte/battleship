from ship import *


# Common Error
class GameError(Exception):
    pass


# Decorators
def returnerror(error: Exception):
    def decorator(function):
        def wrapper(*args, **kwargs):
            try:
                return function(*args, **kwargs)
            except error as e:
                return e
        return wrapper
    return decorator


# Base Errors
class SetupError(GameError):
    def __init__(self, message: str, gameObject: ShipTransformation):
        self.message = message
        self.gameObject = gameObject


class MatchError:
    def __init__(self, message: str):
        self.message = message


# Setup Errors
class ShipOutOfBoundsError(SetupError):
    def __init__(self, message: str, gameObject: ShipTransformation, cells: list[tuple[int, int]]):
        super().__init__(message, gameObject)
        self.cells = cells


class CollisionError(SetupError):
    def __init__(self, message: str, gameObject: ShipTransformation, collidedWith: dict[Ship, list[tuple[int, int]]]):
        super().__init__(message, gameObject)
        self.collidedWith = collidedWith


class MSetupError:
    SetupError = SetupError
    CollisionError = CollisionError
    ShipOutOfBoundsError = ShipOutOfBoundsError


# Match Errors
class HitOutOfBoundsError(MatchError):
    def __init__(self, message: str, cell: tuple[int, int]):
        super().__init__(message)
        self.cell = cell


class AlreadyHitError(MatchError):
    def __init__(self, message: str, cell: tuple[int, int]):
        super().__init__(message)
        self.cell = cell


class MMatchError:
    MatchError = MatchError
    HitOutOfBoundsError = HitOutOfBoundsError
    AlreadyHitError = AlreadyHitError


if __name__ == '__main__':
    print(2.0 in (2, 3, 4))

