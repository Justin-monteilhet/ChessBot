import random
from itertools import chain
from numpy import argmax
import time

from chess import *

values = {None : 0, "pawn" : 1, "knight" : 3, "bishop" : 3, "rook" : 5, "queen" : 9, "king" : 0}

class ChessBot:
    pass


class Random(ChessBot):
    def get_score(self, board:Board, color, depth = 4, alpha = float('-inf'), beta = float('+inf')):

        possibles_moves = board.generate_legal_moves()
        
        return 0, random.choice(list(possibles_moves))
    
    def get_best_move(self, board : Board, color : Color, depth = 4):
        return self.get_score(board, color, depth)
    
    def get_best_move_in_time(self, board : Board, color : Color, time_limit = 1, max_depth = float('+inf')):
        return self.get_score(board, color, max_depth)



class AlphaBeta(ChessBot):

    def __init__(self):
        self.N = 0
        self.cuts = 0

    def predict(self, board, color):
        return self.get_best_move(board, color)

    def get_best_move(self, board : Board, color : Color, depth = 4):
        for d in range(depth - 1):
            s, m = self.get_score_optim(board, color, d)
            if s == float('+inf'):
                return s, m
            
        return self.get_score_optim(board, color, depth)
    
    def get_best_move_in_time(self, board : Board, color : Color, time_limit = 1, max_depth = float('+inf')):
        s, m = None, None
        start = time.time()
        d = 0

        while time.time() - start < time_limit and d <= max_depth:
            d += 1
            s, m = self.get_score_optim(board, color, d)
            if s == float('+inf'):
                return s, m

        print(d)

        return s, m
    
    def evaluation(self, board : Board, color : Color):
        if cm := board.outcome():
            if cm.winner == color : return float('+inf')
            return float('-inf')

        score = 0
        for sq in SQUARES:
            if board.color_at(sq) == color:
                score += values[piece_name(board.piece_at(sq).piece_type)]
            if board.color_at(sq) == (not color):
                score -= values[piece_name(board.piece_at(sq).piece_type)]
        score *= 10

        position_score = 0

        for sq in SQUARES:
            if board.color_at(sq) == color:
                position_score += abs(3.5 - sq // 8)

        score -= position_score / (3.5 * 16)
        return score

    def eval_move(self, board : Board, move : Move, color : Color):
        board.push(move)
        s = self.evaluation(board, color)
        board.pop()
        return s

    def get_score(self, board:Board, color, depth, alpha = float('-inf'), beta = float('+inf')):
        self.N += 1

        your_turn = (board.turn == color)

        if depth == 0:
            return self.evaluation(board, color), None
        if not ((cm := board.outcome()) is None):
            if cm.winner == color : 
                return float('+inf'), None
            return float('-inf'), None

        possibles_moves = board.generate_legal_moves()
        default = next(possibles_moves)

        if your_turn:
            best_move = default
            best_ev = float("-inf")

            for m in chain([default], possibles_moves):
                
                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s > best_ev:
                    best_move = m
                    best_ev = s

                if best_ev >= beta:
                    self.cuts += 1
                    return best_ev, best_move
                
                alpha = max(best_ev, alpha)
            
            return best_ev, best_move

        else:
            worst_move = default
            worst_ev = float("+inf")

            for m in chain([default], possibles_moves):

                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s < worst_ev:
                    worst_move = m
                    worst_ev = s

                if worst_ev <= alpha:
                    self.cuts += 1
                    return worst_ev, worst_move
                
                beta = min(worst_ev, beta)

            return worst_ev, worst_move
        
    def get_score_optim(self, board:Board, color, depth, alpha = float('-inf'), beta = float('+inf')):

        your_turn = (board.turn == color)

        if depth == 0:
            self.N += 1
            return self.evaluation(board, color), None

        if not ((cm := board.outcome()) is None):
            if cm.winner == color : 
                return float('+inf'), None
            return float('-inf'), None

        possibles_moves = list(board.generate_legal_moves())
        possibles_moves.sort(key = lambda m : self.eval_move(board, m, board.turn), reverse = True)
        default = possibles_moves[0]

        if your_turn:
            best_move = default
            best_ev = float("-inf")

            for m in possibles_moves:
                
                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s > best_ev:
                    best_move = m
                    best_ev = s

                if best_ev >= beta:
                    return best_ev, best_move
                
                alpha = max(best_ev, alpha)
            
            return best_ev, best_move

        else:
            worst_move = default
            worst_ev = float("+inf")

            for m in possibles_moves:

                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s < worst_ev:
                    worst_move = m
                    worst_ev = s

                if worst_ev <= alpha:
                    return worst_ev, worst_move
                
                beta = min(worst_ev, beta)
            
            return worst_ev, worst_move
        
