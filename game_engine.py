"""
Tic-Tac-Toe Engine with Minimax AI
====================================
Framework-agnostic game logic, deliberately kept separate from the Discord
bot layer so it can be unit tested and verified in isolation before ever
touching a live Discord connection.

The AI uses minimax with alpha-beta pruning. On a 3x3 board this is exhaustive
(game tree is small enough to fully search), so the AI is provably unbeatable:
it will always win or draw, never lose, against any opponent.
"""

from dataclasses import dataclass, field
from typing import Optional

EMPTY = " "
PLAYER_X = "X"
PLAYER_O = "O"

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # columns
    (0, 4, 8), (2, 4, 6),             # diagonals
]


@dataclass
class Board:
    cells: list[str] = field(default_factory=lambda: [EMPTY] * 9)

    def copy(self) -> "Board":
        return Board(cells=self.cells.copy())

    def valid_moves(self) -> list[int]:
        return [i for i, c in enumerate(self.cells) if c == EMPTY]

    def place(self, index: int, player: str) -> None:
        if self.cells[index] != EMPTY:
            raise ValueError(f"Cell {index} is already occupied")
        self.cells[index] = player

    def winner(self) -> Optional[str]:
        for a, b, c in WIN_LINES:
            if self.cells[a] != EMPTY and self.cells[a] == self.cells[b] == self.cells[c]:
                return self.cells[a]
        return None

    def is_full(self) -> bool:
        return EMPTY not in self.cells

    def is_terminal(self) -> bool:
        return self.winner() is not None or self.is_full()

    def render(self) -> str:
        rows = [self.cells[i:i + 3] for i in range(0, 9, 3)]
        return "\n".join(" | ".join(r) for r in rows)


def other(player: str) -> str:
    return PLAYER_O if player == PLAYER_X else PLAYER_X


def minimax(board: Board, player: str, ai_player: str, alpha=-float("inf"), beta=float("inf")) -> int:
    """
    Returns the minimax score of `board` from `ai_player`'s perspective.
    +1 = AI win, -1 = AI loss, 0 = draw. Uses alpha-beta pruning.
    """
    winner = board.winner()
    if winner == ai_player:
        return 1
    if winner is not None:
        return -1
    if board.is_full():
        return 0

    if player == ai_player:
        best = -float("inf")
        for move in board.valid_moves():
            child = board.copy()
            child.place(move, player)
            score = minimax(child, other(player), ai_player, alpha, beta)
            best = max(best, score)
            alpha = max(alpha, best)
            if beta <= alpha:
                break
        return best
    else:
        best = float("inf")
        for move in board.valid_moves():
            child = board.copy()
            child.place(move, player)
            score = minimax(child, other(player), ai_player, alpha, beta)
            best = min(best, score)
            beta = min(beta, best)
            if beta <= alpha:
                break
        return best


def best_move(board: Board, ai_player: str) -> int:
    """Returns the optimal move index for ai_player using minimax search."""
    best_score = -float("inf")
    move_choice = None
    for move in board.valid_moves():
        child = board.copy()
        child.place(move, ai_player)
        score = minimax(child, other(ai_player), ai_player)
        if score > best_score:
            best_score = score
            move_choice = move
    return move_choice
