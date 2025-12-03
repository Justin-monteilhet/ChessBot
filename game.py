import chess

from chess_bot import *


TIME_LIMIT = 6000


class Game:
    def __init__(self, white : ChessBot, black : ChessBot, starting_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR"):
        self.white = white
        self.black = black
        self.board = chess.Board()
        self.board.set_board_fen(starting_fen)
        self.current_player = self.white
        self.boards = [self.board.board_fen()]
        self.scores = []
        self.length = 0

    def play_turn(self, time_limit = 0.5):
        score, chosen_move = self.current_player.get_best_move_in_time(self.board, self.board.turn, time_limit, max_depth = 3)
        self.board.push(chosen_move)

        self.boards.append(self.board.board_fen())
        self.scores.append(score)
        self.length += 1

        self.current_player = self.white if self.board.turn else self.black
    
    def play_game(self, time_limit_per_turn = 1):

        start = time.time()
        while time.time() - start < TIME_LIMIT:
            self.play_turn(time_limit_per_turn)

            cm = self.board.outcome()
            if not cm is None:
                return cm
                
        return 0

    def __len__(self):
        return self.length