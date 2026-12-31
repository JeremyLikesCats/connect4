from math import floor, ceil
import os
WIDTH = 7
HEIGHT = 6
ORDER = [i for j in zip(list(range(WIDTH))[WIDTH//2:], reversed(list(range(WIDTH))[:WIDTH//2])) for i in j]
if WIDTH % 2 == 1:
    ORDER.append(WIDTH-1)

NUM_SQUARES = WIDTH * HEIGHT
DIRECTIONS = [1, HEIGHT+1, HEIGHT, HEIGHT+2]

CENTER_PIECE_SCORE = 0.5
THREE_IN_A_ROW_SCORE = 1

class Board:
    """Keeps track of the game.
    Bitboard are stored according to this guideline: https://github.com/denkspuren/BitboardC4/blob/master/BitboardDesign.md.
    We use a bitboard with dimensions (WIDTH by HEIGHT + 1) - the top row is always supposed to be 0 in order to make things like checking for wins possible."""
    def __init__(self):
        self.value = 0
        self.nturns = 0
        
    def play(self, heights: list[int], column: int) -> None: # Column counts starting from 0
        """Play the move in a chosen column, and update the board/heights accordingly. Returns the position of the added piece in terms of bits.
        Column: Column where a piece is dropped. Starts counting from 0 -> WIDTH.
        Side: Either side 1 or side 2."""
        new_place = 1 << heights[column]
        self.value ^= new_place
        heights[column] += 1
        self.nturns += 1
    
    def unplay(self, heights: list[int], column: int) -> None:
        new_place = 1 << (heights[column]-1)
        self.value ^= new_place
        heights[column] -= 1
        self.nturns -= 1
        
    def has_won(self) -> bool:
        return self.winning(self.value)
    
    def winning(self, bitboard):
        """Returns True if the position is winning."""
        # With the help of https://github.com/denkspuren/BitboardC4/blob/master/BitboardDesign.md!
        bb = 0
        for direction in DIRECTIONS:
            bb = bitboard & (bitboard >> direction)
            if ((bb & (bb >> (2 * direction))) != 0):
                return True
        return False
    
    def is_winning_move(self, heights, column):
        return True if self.winning(((1 << heights[column]) ^ self.value)) else False

    def count_middle_squares(self) -> float:
        # if width is even then we use both columns and divide the final by half
        
        total = 0
        middle_column_beginning = WIDTH//2 * (HEIGHT+1)
        for i in range(middle_column_beginning, middle_column_beginning + HEIGHT):
            total += (self.value) >> i & 1
        
        if WIDTH // 2 == 0:
            middle_column_beginning += HEIGHT+1
            for i in range(middle_column_beginning, middle_column_beginning + HEIGHT):
                total += (self.value) >> i & 1
            total /= 2
        return total
            
    def count_three_rows(self, bitboard):
        total = 0
        bb = 0
        for direction in DIRECTIONS:
            bb = bitboard & (bitboard >> direction)
            if ((bb & (bitboard >> (2 * direction))) != 0):
                total += 1
        return total

class Game:
    """Manages the Board and Players."""
    def __init__(self):        
        ## Piece boards
        self.board1 = Board()
        self.board2 = Board()
        
        ## Height memory
        self.heights = list(range(0, WIDTH * (HEIGHT+1), HEIGHT + 1))
        
        self.history = ""
        self.p1turn = True
        
        self.top = 0
        for i in range(WIDTH):
            self.top += 1 << (HEIGHT + i * (HEIGHT+1))
        self.game_running = True
        self.clear_screen()
        self.start()
        
        
    def start(self):
        self.display_board()
        while self.game_running:
            self.game_loop()
    
    def game_loop(self):
        self.display_board()
        if self.p1turn:
            column = int(input("Player 1, what column would you like to drop a piece into?"))
            while not (0 <= column < WIDTH and self.possible(self.heights, column)):
                print("Invalid input!")
                column = int(input("Player 1, what column would you like to drop a piece into?"))
            if self.possible(self.heights, column):
                self.board1.play(self.heights, column)
            if self.board1.has_won():
                self.display_board()
                print("Player 1 win!")
                self.game_running = False
            self.p1turn = False
        else:
            self.board2.play(self.heights, self.get_best_move(self.heights, False, self.board1, self.board2, 7))
            
            
            if self.board2.has_won():
                self.display_board()
                print("Player 2 win!")
                self.game_running = False
                
            self.p1turn = True
        if self.is_full(self.board1, self.board2) and self.game_running:
            print("Draw!")
            self.game_running = False
        
    
    def negamax(self, heights: list[int], p1turn: bool, board1: Board, board2: Board, alpha: float, beta: float, depth):
        """Find the next best move for the ai to play - I will be using Pascal Pons's method of the score being the total number of possible moves - number of moves you play before you win."""
        
        if depth == 0:
            return self.judge_board(p1turn, board1, board2)
        
        if self.is_full(board1, board2): # Draw
            return 0
        
        if p1turn: # Check if next move is a win
            for i in ORDER:
                if self.possible(heights, i) and board1.is_winning_move(heights, i):
                    return ceil(NUM_SQUARES / 2) - board1.nturns
        else:
            for i in ORDER:
                if self.possible(heights, i) and board2.is_winning_move(heights, i):
                    return floor(NUM_SQUARES / 2) - board2.nturns

        best_score = -NUM_SQUARES
        
        
        for i in range(WIDTH):
            if self.possible(heights, i):
                if p1turn:
                    b1 = Board()
                    b1.value = board1.value
                    b1.nturns = board1.nturns
                    newheights = heights.copy()
                    b1.play(newheights, i)
                    score = -self.negamax(newheights, False, b1, board2, -beta, -alpha, depth-1)
                    if score > best_score:
                        best_score = score
                    if score > alpha:
                        alpha = score
                    if alpha >= beta:
                        break
                    
                else:
                    b2 = Board()
                    b2.value = board2.value
                    b2.nturns = board2.nturns
                    newheights = heights.copy()
                    b2.play(newheights, i)
                    score = -self.negamax(newheights, True, board1, b2, -beta, -alpha, depth-1)
                    if score > best_score:
                        best_score = score
                    if score > alpha:
                        alpha = score
                    if alpha >= beta:
                        break
                    
        return best_score
    
    def get_best_move(self, heights: list[int], p1turn: bool, board1: Board, board2: Board, depth: int):
        best_score = -NUM_SQUARES
        best_move = ORDER[0]
        for i in ORDER:
            if self.possible(heights, i):
                if p1turn:
                    board1.play(heights, i)
                else:
                    board2.play(heights, i)
                
                score = -self.negamax(heights, not p1turn, board1, board2, -NUM_SQUARES, NUM_SQUARES, depth)
                
                if p1turn:
                    board1.unplay(heights, i)
                else:
                    board2.unplay(heights, i)
                
                if score > best_score:
                    best_score = score
                    best_move = i
        return best_move
          
    def judge_board(self, p1turn: bool, board1: Board, board2: Board):
        # Give each center piece a score of 0.5
        # Give each 3-in-a-row a score of 1
        score = 0
        if p1turn:
            board = board1
        else:
            board = board2
        
        # CENTER PIECES
        score += CENTER_PIECE_SCORE * board.count_middle_squares()
        score += THREE_IN_A_ROW_SCORE * board.count_three_rows(board.value)
        return score
    
    def display_board(self):
        self.clear_screen()
        for row in range(HEIGHT-1, -1, -1):
            for column in range(WIDTH):
                
                num = row + column * (HEIGHT+1)
                if (self.board1.value >> num) & 1:
                    print('🔴', end="")
                elif (self.board2.value >> num) & 1:
                    print('🔵', end="")
                else:
                    print('⚪', end="")
            print()
        print(" ".join([str(i) for i in list(range(WIDTH))]))
    
    def possible(self, heights: list[int], column: int):
        """Returns True if it is possible to play a move in a specified column."""
        if ((1 << heights[column]) & self.top != 0):
            return False
        else:
            return True

    def is_full(self, board1: Board, board2: Board):
        """Returns true if the board is full. Useful because you can check if a position is a draw by first checking if no players are winning, then running this function."""
        if board1.nturns + board2.nturns == (WIDTH * HEIGHT):
            return True
        return False

    def clear_screen(self):
        # from https://www.geeksforgeeks.org/python/clear-screen-python/
        if os.name == "nt":
            os.system("cls")
        else:
            os.system("clear")


game = Game()
