from chess import *

from numpy import argmax


values = {None : 0, "pawn" : 1, "knight" : 3, "bishop" : 3, "rook" : 5, "queen" : 9, "king" : 0}


class ChessBot:

    def __init__(self):
        self.N = 0

    def predict(self, board, color):
        return self.get_best_move(board, color)

    def get_best_move(self, board : Board, color : Color, depth):
        s, move = self.get_score(board, color, depth)
        return s, move
    
    def evaluation(self, board : Board, color : Color):
        if cm := board.outcome():
            print('END')
            if cm.winner == color : return float('+inf')
            return float('-inf')

        score = 0
        for sq in SQUARES:
            if board.color_at(sq) == color:
                score += values[piece_name(board.piece_at(sq).piece_type)]
            if board.color_at(sq) == (not color):
                score -= values[piece_name(board.piece_at(sq).piece_type)]

        print('ev : ', score)
        return score


    def get_score(self, board:Board, color, depth, alpha = float('-inf'), beta = float('+inf')):

        print('depth : ', depth)
        print(board)
        print('-')

        self.N += 1
        your_turn = (board.turn == color)

        if depth == 0:
            return self.evaluation(board, color), None

        if not ((cm := board.outcome()) is None):
            print('end at depth ', depth)
            if cm.winner == color : 
                return float('+inf'), None
            return float('-inf'), None

        possibles_moves = board.generate_legal_moves()
        
        if your_turn:
            best_move = None
            best_ev = float("-inf")

            for m in possibles_moves:
                
                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s > best_ev:
                    best_move = m
                    best_ev = s

                if best_ev >= beta:
                    print("coupure beta")
                    return best_ev, best_move
                
                alpha = max(best_ev, alpha)
                
            print('returning ', best_move)
            return best_ev, best_move

        else:
            worst_move = None
            worst_ev = float("+inf")

            for m in possibles_moves:

                board.push(m)
                s, _ = self.get_score(board, color, depth - 1, alpha, beta)
                board.pop()

                if s < worst_ev:
                    worst_move = m
                    worst_ev = s

                if worst_ev <= alpha:
                    print("coupure alpha, alpha = ", alpha, ' beta = ', beta)
                    return worst_ev, worst_move
                
                beta = min(worst_ev, beta)
            
            print('returning ', worst_move)

            return worst_ev, worst_move
        

        
        
