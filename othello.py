"""Command-line Othello (Reversi) game.

Run this script to play a game of Othello in the terminal. The game
supports two modes:

1. Human vs Human
2. Human vs Simple AI (AI picks the move flipping the most discs)

Moves are entered as coordinates like "d3" (column letter followed by row
number). Columns are labeled a-h and rows 1-8.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Optional, Tuple

BOARD_SIZE = 8
EMPTY = "."
BLACK = "B"
WHITE = "W"

DIRECTIONS: Tuple[Tuple[int, int], ...] = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)


@dataclass(frozen=True)
class Move:
    row: int
    col: int

    @classmethod
    def from_notation(cls, notation: str) -> Optional["Move"]:
        """Create a Move from algebraic notation like "d3".

        Returns ``None`` if the notation is invalid.
        """
        notation = notation.strip().lower()
        if len(notation) != 2:
            return None
        col_char, row_char = notation
        if not ("a" <= col_char <= "h" and row_char.isdigit()):
            return None
        row = int(row_char) - 1
        col = ord(col_char) - ord("a")
        if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
            return None
        return cls(row=row, col=col)

    def to_notation(self) -> str:
        return f"{chr(self.col + ord('a'))}{self.row + 1}"


def create_board() -> List[List[str]]:
    board = [[EMPTY for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    mid = BOARD_SIZE // 2
    board[mid - 1][mid - 1] = WHITE
    board[mid][mid] = WHITE
    board[mid - 1][mid] = BLACK
    board[mid][mid - 1] = BLACK
    return board


def print_board(board: List[List[str]]) -> None:
    header = "  " + " ".join(chr(ord("a") + i) for i in range(BOARD_SIZE))
    print(header)
    for idx, row in enumerate(board, start=1):
        print(f"{idx} " + " ".join(row))
    print()


def opponent(player: str) -> str:
    return BLACK if player == WHITE else WHITE


def on_board(row: int, col: int) -> bool:
    return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE


def discs_to_flip(
    board: List[List[str]], player: str, move: Move
) -> List[Tuple[int, int]]:
    if board[move.row][move.col] != EMPTY:
        return []

    flips: List[Tuple[int, int]] = []
    for d_row, d_col in DIRECTIONS:
        temp: List[Tuple[int, int]] = []
        r, c = move.row + d_row, move.col + d_col
        while on_board(r, c) and board[r][c] == opponent(player):
            temp.append((r, c))
            r += d_row
            c += d_col
        if on_board(r, c) and board[r][c] == player and temp:
            flips.extend(temp)
    return flips


def get_valid_moves(board: List[List[str]], player: str) -> Dict[Move, List[Tuple[int, int]]]:
    valid: Dict[Move, List[Tuple[int, int]]] = {}
    for row in range(BOARD_SIZE):
        for col in range(BOARD_SIZE):
            move = Move(row, col)
            flips = discs_to_flip(board, player, move)
            if flips:
                valid[move] = flips
    return valid


def apply_move(board: List[List[str]], player: str, move: Move, flips: Iterable[Tuple[int, int]]) -> None:
    board[move.row][move.col] = player
    for r, c in flips:
        board[r][c] = player


def score_board(board: List[List[str]]) -> Tuple[int, int]:
    black = sum(cell == BLACK for row in board for cell in row)
    white = sum(cell == WHITE for row in board for cell in row)
    return black, white


def choose_ai_move(moves: Dict[Move, List[Tuple[int, int]]]) -> Tuple[Move, List[Tuple[int, int]]]:
    # Pick the move that flips the most discs. Break ties by natural ordering.
    return max(moves.items(), key=lambda item: (len(item[1]), item[0].row, item[0].col))


def prompt_player_move(player: str, moves: Dict[Move, List[Tuple[int, int]]]) -> Move:
    notation_moves = {move.to_notation(): move for move in moves}
    while True:
        raw = input(f"Player {player}, enter your move ({', '.join(sorted(notation_moves))}): ")
        move = Move.from_notation(raw)
        if move and move in moves:
            return move
        print("Invalid move. Please try again.")


def play_game(vs_ai: bool = False) -> None:
    board = create_board()
    player = BLACK  # Black goes first

    print("Welcome to Othello! Black goes first.\n")
    print_board(board)

    while True:
        moves = get_valid_moves(board, player)
        if not moves:
            if not get_valid_moves(board, opponent(player)):
                print("No valid moves for either player. Game over!\n")
                break
            print(f"Player {player} has no valid moves and must pass.\n")
            player = opponent(player)
            continue

        if vs_ai and player == WHITE:
            move, flips = choose_ai_move(moves)
            print(f"AI chooses move {move.to_notation()}\n")
        else:
            move = prompt_player_move(player, moves)
            flips = moves[move]

        apply_move(board, player, move, flips)
        print_board(board)
        player = opponent(player)

    black_score, white_score = score_board(board)
    print(f"Final Score - Black: {black_score}, White: {white_score}")
    if black_score > white_score:
        print("Black wins!")
    elif white_score > black_score:
        print("White wins!")
    else:
        print("It's a tie!")


def main() -> None:
    print("Choose game mode:")
    print("1. Human vs Human")
    print("2. Human vs AI")
    choice = input("Enter 1 or 2: ").strip()
    vs_ai = choice == "2"
    play_game(vs_ai=vs_ai)


if __name__ == "__main__":
    main()
