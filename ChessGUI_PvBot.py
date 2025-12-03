import pygame as pg
import torch


from deep_chess_bot import DeepAlphaBeta, BoardEvaluator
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




model = BoardEvaluator()
model.load_state_dict(torch.load("./models/BoardEvaluator_V2", weights_only=True))
cb = DeepAlphaBeta(model)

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

        self.pieces = []
        self.update_pieces()

        self.dragged_piece = None
        self.drag_offset = [-self.cell_size / 2, -self.cell_size / 2]

        self.drag_origin = None
        self.drag_range = []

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

    def get_mouse_grid_coord(self):
        mouse_coords = pg.mouse.get_pos()
        return self.coords_to_grid(mouse_coords)
    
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

    def get_piece(self):
        grid_coords = self.get_mouse_grid_coord()
        for p in self.pieces:
            if self.coords_to_grid(p.pos) == grid_coords: 
                return p 

    def set_drag(self):
        self.dragged_piece = self.get_piece()

        if self.dragged_piece is None : return
        if self.dragged_piece.chess_piece.color != self.board.turn : 
            self.dragged_piece = None
            return
        
        self.drag_origin = coords_to_square(self.get_mouse_grid_coord())
        self.drag_range = get_range(self.board, self.drag_origin)

    def reset_drag(self):
        self.dragged_piece.pos = self.grid_to_coords(sq_to_coords(self.drag_origin))
        self.dragged_piece = None
        self.drag_range = []
    
    def drop_piece(self, pos):
        self.dragged_piece.pos = self.round(pos)
        move = None
        for m in self.drag_range:
            if m.to_square == coords_to_square(self.coords_to_grid(pos)):
                move = m

        self.board.push(move)
        self.dragged_piece = None
        self.drag_range = []

        self.update_pieces()
        self.next_turn()

    def bot_play(self):
        score, chosen_move = cb.get_best_move_in_time(self.board, BLACK)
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
            
            if self.board.turn == WHITE:
                # human
                for event in events:
                    if event.type == pg.MOUSEBUTTONDOWN:
                        if not event.button == 1: break
                        self.set_drag()

                    if event.type == pg.MOUSEMOTION and not (self.dragged_piece is None):
                        self.dragged_piece.pos = add(event.pos, self.drag_offset)
                    
                    if event.type == pg.MOUSEBUTTONUP:
                        if not event.button == 1: break
                        if self.dragged_piece is None : break
                        
                        # is move legal ?
                        if not self.get_mouse_grid_coord() in [sq_to_coords(m.to_square) for m in self.drag_range]:
                            self.reset_drag()

                        else:
                            self.drop_piece(event.pos)

            else:
                self.bot_play()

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
        
        for pos in [sq_to_coords(m.to_square) for m in self.drag_range]:
            s = pg.Surface((c_size, c_size))
            s.set_alpha(90)
            s.fill((0, 165, 0))
            self.window.blit(s, ([c_size * pos[1], c_size * pos[0]]))
        
        for p in self.pieces:
            self.window.blit(p.surface, p.pos)

        pg.display.update()

G = ChessGUI()
G.run()