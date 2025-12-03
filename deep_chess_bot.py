import torch
from torch import nn
import random


from chess_bot import *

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