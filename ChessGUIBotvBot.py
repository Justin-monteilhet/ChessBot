import pygame as pg


#from deep_chess_bot import DeepAlphaBeta, BoardEvaluator
from chess import *
from chess_bot import *

pg.init()
pg.font.init()
pg.mixer.init()

white, black = (200, 173, 127), (92, 67, 48)

names = {'P' : 'pawn', 'K' : 'king', 'N' : 'knight', 'Q' : 'queen', 'B' : 'bishop', 'R' : 'rook'}

def color(c):
    return 'white' if c else 'black'

def coords_to_square(coords):
    return square(coords[1], 7 - coords[0])

def sq_to_coords(sq):
    return [7 - sq // 8, sq % 8]

def get_range(board : Board, sq : Square):
    rng = []
    for m in board.generate_legal_moves():
        if m.from_square == sq:
            rng.append(m)
    return rng

def add(x, y):
    return [x[i] + y[i] for i in range(len(x))]

cb = AlphaBeta()

class Piece:
    def __init__(self, chess_piece : Piece, position):
        self.surface = pg.image.load('Pieces/' + color(chess_piece.color) + '-' + names[chess_piece.symbol().upper()] + '.png')
        self.chess_piece = chess_piece
        self.pos = position


class ChessGUI:
    def __init__(self) -> None:
        self.clock = pg.time.Clock()
        self.fps = 60
        self.play = True
        self.freeze = False

        self.size = (600, 600)
        self.cell_size = self.size[0] / 8
        self.window = pg.display.set_mode(self.size)

        self.board = Board()
        self.last_move_clock = time.time()

        self.pieces = []
        self.update_pieces()


    def next_turn(self):
        cm = self.board.outcome()
        if cm is None : return
        if cm.winner == WHITE:
            print(f"Echec et mat : Les blancs gagnent")
            self.freeze = True

        if cm.winner == BLACK:
            print(f"Echec et mat : Les noirs gagnent")
            self.freeze = True

        if cm.winner is None:
            print(f"Egalité, fin de partie.")
            self.freeze = True

    def coords_to_grid(self, pos):
        return [int(pos[1] / self.cell_size), int(pos[0] / self.cell_size)]

    def grid_to_coords(self, pos):
        return [self.cell_size * pos[1], self.cell_size * pos[0]]

    def round(self, pos):
        return [self.cell_size * int(pos[0] / self.cell_size), self.cell_size * int(pos[1] / self.cell_size)]

    def update_pieces(self):
        self.pieces = []
        for sq in SQUARES:
            pos = sq_to_coords(sq)
            if p := self.board.piece_at(sq):
                self.pieces.append(Piece(p, [pos[1] * self.cell_size, pos[0] * self.cell_size]))

    def bot_play(self):
        score, chosen_move = cb.get_best_move_in_time(self.board, self.board.turn)
        print(score, chosen_move)
        self.board.push(chosen_move)

        self.update_pieces()
        self.next_turn()

    def run(self):
        while self.run :
            events = pg.event.get()
            for event in events:
                if event.type == pg.QUIT:
                    self.run = False

            if self.freeze == True : continue
            
            if time.time() - self.last_move_clock > 0.5:
                self.bot_play()
                self.last_move_clock = time.time()

            self.draw_grid()

            self.clock.tick(self.fps) 
            pg.display.flip()

        pg.quit()

    def draw_grid(self):
        self.window.fill(white)
        c_size = self.cell_size
        cnt = 0
        for i in range(8):
            for z in range(8):
                if cnt % 2 == 0:
                    pg.draw.rect(self.window, white,[c_size * z, c_size * i, c_size, c_size])
                else:
                    pg.draw.rect(self.window, black, [c_size * z, c_size * i, c_size, c_size])
                cnt += 1
            cnt -= 1
        
        for p in self.pieces:
            self.window.blit(p.surface, p.pos)

        pg.display.update()

G = ChessGUI()
G.run()