WIDTH = 10
HEIGHT = 10
DIRECTIONS = [1, HEIGHT+1, HEIGHT, HEIGHT+2]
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
        self.start()
        
        
    def start(self):
        while True:
            self.game_loop()
    
    def game_loop(self):
        if self.p1turn:
            column = int(input("Player 1, what column would you like to drop a piece into?"))
            if self.possible(self.heights, column):
                self.board1.play(self.heights, column)
            if self.board1.has_won():
                print("Player 1 win!")
            self.p1turn = False
        else:
            column = int(input("Player 2, what column would you like to drop a piece into?"))
            if self.possible(self.heights, column):
                self.board2.play(self.heights, column)
            if self.board2.has_won():
                print("Player 2 win!")
            self.p1turn = True
        self.display_board()
    
    def minimax(self):
        """Find the next best move for the ai to play - I will be using Pascal Pons's method of the score being the number of moves you play before you win."""
        
    def display_board(self):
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
    
    def possible(self, heights: list[int], column: int):
        """Returns True if it is possible to play a move in a specified column."""
        if ((1 << heights[column]) & self.top != 0):
            return False
        else:
            return True


class Board:
    """Keeps track of the game.
    Bitboard are stored according to this guideline: https://github.com/denkspuren/BitboardC4/blob/master/BitboardDesign.md.
    We use a bitboard with dimensions (WIDTH by HEIGHT + 1) - the top row is always supposed to be 0 in order to make things like checking for wins possible."""
    def __init__(self):
        self.value = 0
        
    def play(self, heights: list[int], column: int) -> None: # Column counts starting from 0
        """Play the move in a chosen column, and update the board/heights accordingly. Returns the position of the added piece in terms of bits.
        Column: Column where a piece is dropped. Starts counting from 0 -> WIDTH.
        Side: Either side 1 or side 2."""
        new_place = 1 << heights[column]
        self.value ^= new_place
        heights[column] += 1
        
    def has_won(self) -> bool:
        """Returns True if the position is winning."""
        # With the help of https://github.com/denkspuren/BitboardC4/blob/master/BitboardDesign.md!
        bb = 0
        bitboard = self.value
        for direction in DIRECTIONS:
            bb = bitboard & (bitboard >> direction)
            if ((bb & (bb >> (2 * direction))) != 0):
                return True
        return False
        

game = Game()
