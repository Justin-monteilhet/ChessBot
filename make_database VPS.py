import torch
from torch import nn
from chess import *
import multiprocessing as mp
from itertools import chain
import random
import time

TIME_LIMIT = 6000
values = {None : 0, "pawn" : 1, "knight" : 3, "bishop" : 3, "rook" : 5, "queen" : 9, "king" : 0}
vectors = {
    'P' : [1, 0, 0, 0, 0, 0], 
    'R' : [0, 1, 0, 0, 0, 0], 
    'B' : [0, 0, 1, 0, 0, 0], 
    'N' : [0, 0, 0, 1, 0, 0], 
    'K' : [0, 0, 0, 0, 1, 0], 
    'Q' : [0, 0, 0, 0, 0, 1], 
    'p' : [-1, 0, 0, 0, 0, 0], 
    'r' : [0, -1, 0, 0, 0, 0], 
    'b' : [0, 0, -1, 0, 0, 0], 
    'n' : [0, 0, 0, -1, 0, 0], 
    'k' : [0, 0, 0, 0, -1, 0], 
    'q' : [0, 0, 0, 0, 0, -1], 
}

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


def fen_to_board(fen):
    b = Board()
    b.set_fen(fen)
    board = [[None for _ in range(8)] for _ in range(8)]
    piece_map = b.piece_map()
    
    for i in range(64):
        if i in piece_map:
            symb = piece_map[i].symbol()
            board[7 - i // 8][i % 8] = vectors[symb]
            
        else:
            board[7 - i // 8][i % 8] = [0, 0, 0, 0, 0, 0]
    
    return board


class BoardEvaluator(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(6, 16, kernel_size = (3, 3), padding = 1)
        self.conv2 = nn.Conv2d(16, 32, kernel_size = (3, 3), padding = 1)
        self.conv3 = nn.Conv2d(32, 64, kernel_size = (3, 3), padding = 1)
        self.avgpool = nn.AdaptiveAvgPool2d((4, 4))
        self.conv4 = nn.Conv2d(64, 64, kernel_size = (2, 2), stride = (2, 2))
        self.conv5 = nn.Conv2d(64, 64, kernel_size = (2, 2), stride = (2, 2))
        
        self.flatten = nn.Flatten()
        self.lin1 = nn.Linear(64, 128)
        self.lin2 = nn.Linear(128, 1)

        self.conv88 = nn.Sequential(
            self.conv1,
            nn.ReLU(),
            self.conv2,
            nn.ReLU(),
            self.conv3,
        )

        self.conv81 = nn.Sequential(
            self.conv4, nn.ReLU(), self.conv5
        )

        self.lin = nn.Sequential(
            self.lin1, nn.ReLU(), nn.Dropout(0.5), self.lin2, nn.Dropout(0.5)
        )
    
    def forward(self, x):
        x = self.conv88(x)
        x = self.avgpool(x)
        x = self.conv81(x).squeeze()
        x = self.lin(x)
        return torch.sigmoid(x) * 2 - 1
        # convert C, W, H to W, H, C for avgpool and flatten


class DeepAlphaBeta(AlphaBeta):
    def __init__(self, model):
        self.N2 = 0
        super().__init__()
        self.model = model
        self.model.eval()

    def evaluation(self, board : Board, color : Color):
        self.N2 += 1
        factor = 1 if color else -1
        fen = board.board_fen()
        board_tensor = torch.FloatTensor(fen_to_board(fen)).permute((2, 0, 1))
        return factor * float(self.model(board_tensor).detach())


class Game:
    def __init__(self, white : ChessBot, black : ChessBot, starting_fen = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR"):
        self.white = white
        self.black = black
        self.board = Board()
        self.board.set_board_fen(starting_fen)
        self.current_player = self.white
        self.boards = [self.board.board_fen()]
        self.scores = []
        self.length = 0

    def play_turn(self, time_limit = 0.5):
        print(self.board)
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


model1 = BoardEvaluator()
model1.load_state_dict(torch.load("./models/BoardEvaluator_V2", weights_only=True, map_location='cpu'))

model2 = BoardEvaluator()
model2.load_state_dict(torch.load("./models/BoardEvaluator_V1", weights_only=True, map_location='cpu'))

bot1 = DeepAlphaBeta(model1)
bot2 = Random()

def get_game_history(b1, b2):
    game = Game(b1, b2)
    result = game.play_game()

    if result.termination != Termination.CHECKMATE:
        print(result.termination, end=' - ')
        return None

    factor = 1 if result.winner else -1
    games = [(fen, factor * i / len(game)) for i, fen in enumerate(game.boards)]
    return games


def push_game_in_db(boards):
    if not boards : 
        print("Empty / None boards")
        return
    
    with open('databases/games2.txt', 'a') as f:
        for fen, score in boards:
            f.write(f"{fen},{score},{len(boards)}\n")


def store_games(N):
    for i in range(N):
        print('\n', i)
        while 1:
            boards = get_game_history(bot1, bot2)
            if boards != None and boards[-1][1] > 0 and len(boards) < 150:
                break
        push_game_in_db(boards)

        while 1:
            boards = get_game_history(bot2, bot1)
            if boards != None and boards[-1][1] < 0 and len(boards) < 150:
                break
        push_game_in_db(boards)


if __name__ == '__main__':
    store_games(1)