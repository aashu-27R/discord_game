import random
from game_engine import Board, PLAYER_X, PLAYER_O, best_move, other


def test_win_detection_row():
    b = Board()
    for i in (0, 1, 2):
        b.place(i, PLAYER_X)
    assert b.winner() == PLAYER_X


def test_win_detection_column():
    b = Board()
    for i in (1, 4, 7):
        b.place(i, PLAYER_O)
    assert b.winner() == PLAYER_O


def test_win_detection_diagonal():
    b = Board()
    for i in (0, 4, 8):
        b.place(i, PLAYER_X)
    assert b.winner() == PLAYER_X


def test_no_winner_on_empty_board():
    b = Board()
    assert b.winner() is None


def test_draw_detection():
    # A full board with no winner
    b = Board(cells=list("XOXXOOOXX"))
    assert b.winner() is None
    assert b.is_full()
    assert b.is_terminal()


def test_invalid_move_raises():
    b = Board()
    b.place(0, PLAYER_X)
    try:
        b.place(0, PLAYER_O)
        assert False, "Expected ValueError on occupied cell"
    except ValueError:
        pass


def test_ai_takes_winning_move_when_available():
    # X has two in a row (0,1), should take cell 2 to win immediately
    b = Board(cells=["X", "X", " ", "O", "O", " ", " ", " ", " "])
    move = best_move(b, PLAYER_X)
    assert move == 2


def test_ai_blocks_opponent_winning_move():
    # O is about to win at cell 2 (0,1 filled with O), X (AI) must block
    b = Board(cells=["O", "O", " ", "X", " ", " ", " ", " ", " "])
    move = best_move(b, PLAYER_X)
    assert move == 2


def play_random_vs_ai(ai_player: str, rng: random.Random) -> str:
    """Play one full game: AI (minimax) vs a random-move opponent. Returns 'AI', 'OPPONENT', or 'DRAW'."""
    board = Board()
    current = PLAYER_X  # X always moves first
    while not board.is_terminal():
        if current == ai_player:
            move = best_move(board, ai_player)
        else:
            move = rng.choice(board.valid_moves())
        board.place(move, current)
        current = other(current)

    winner = board.winner()
    if winner is None:
        return "DRAW"
    return "AI" if winner == ai_player else "OPPONENT"


def test_ai_never_loses_simulation():
    """
    Core correctness guarantee: run many simulated games against a random
    opponent, with the AI playing both X and O across trials, and assert
    zero AI losses.
    """
    rng = random.Random(123)
    results = {"AI": 0, "OPPONENT": 0, "DRAW": 0}
    num_games = 1000

    for i in range(num_games):
        ai_player = PLAYER_X if i % 2 == 0 else PLAYER_O
        outcome = play_random_vs_ai(ai_player, rng)
        results[outcome] += 1

    assert results["OPPONENT"] == 0, f"AI lost {results['OPPONENT']} games -- should be impossible"
    print(f"\nResults over {num_games} games: {results}")
    return results


if __name__ == "__main__":
    rng = random.Random(123)
    results = {"AI": 0, "OPPONENT": 0, "DRAW": 0}
    num_games = 1000
    for i in range(num_games):
        ai_player = PLAYER_X if i % 2 == 0 else PLAYER_O
        outcome = play_random_vs_ai(ai_player, rng)
        results[outcome] += 1
    print(f"Results over {num_games} games (AI vs random opponent): {results}")
    assert results["OPPONENT"] == 0
    print("Verified: AI never lost a single game.")
