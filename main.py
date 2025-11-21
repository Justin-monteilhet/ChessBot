import chess
from chess_bot import ChessBot

cb = ChessBot()
board = chess.Board()
board.set_fen('4k3/8/8/R6Q/8/8/8/4K3')
print(board)
print(cb.get_score(board, chess.WHITE, depth = 2))