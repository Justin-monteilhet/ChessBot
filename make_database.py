import torch
from deep_chess_bot import DeepAlphaBeta, BoardEvaluator
from game import Game
from chess import *
from chess_bot import *
import multiprocessing as mp


model = BoardEvaluator()
model.load_state_dict(torch.load("./models/BoardEvaluator_V2", weights_only=True))

bot1 = DeepAlphaBeta(model)
bot2 = bot1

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