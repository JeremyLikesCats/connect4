WIDTH = 20
HEIGHT = 10

class Game:
    """Manages the Board and Players."""
    def __init__(self):
        ## Main board
        self.board = Board()
        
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
        print(bin(self.top))
            
        
        self.start()
        
        
    def start(self):
        while True:
            self.game_loop()
    
    def game_loop(self):
        if self.p1turn:
            column = int(input("Player 1, what column would you like to drop a piece into?"))
            if self.possible(column):
                self.play(column, 1)
            if self.has_won(1):
                print("Player 1 win!")
            self.p1turn = False
        else:
            column = int(input("Player 2, what column would you like to drop a piece into?"))
            if self.possible(column):
                self.play(column, 2)
            if self.has_won(2):
                print("Player 2 win!")
            self.p1turn = True
        self.display_board()
    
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
    
    def possible(self, column):
        """Returns True if it is possible to play a move in a specified column."""
        if ((1 << self.heights[column]) & self.top != 0):
            print("NO")
            return False
        else:
            return True
    
    def play(self, column: int, side: int) -> None: # Column counts starting from 0
        """Play the move in a chosen column, and update the board accordingly. Returns the position of the added piece in terms of bits.
        Column: Column where a piece is dropped. Starts counting from 0 -> WIDTH.
        Side: Either side 1 or side 2."""
        new_place = 1 << self.heights[column]
        self.board.value ^= new_place
        if side == 1:
            self.board1.value ^= new_place
        elif side == 2:
            self.board2.value ^= new_place
        self.heights[column] += 1
        print(bin(self.board.value))
    
    def has_won(self, side: int) -> bool:
        """Returns True if one side has won."""
        board = 0
        if side == 1:
            board = self.board1.value
        elif side == 2:
            board = self.board2.value
        
        # HORIZONTAL
        if (board & (board >> 7) & (board >> 14) & (board >> 21) != 0):
            return True
        # VERTICAL
        if (board & (board >> 1) & (board >> 2) & (board >> 3) != 0):
            return True
        # DIAGONAL /
        if (board & (board >> 6) & (board >> 12) & (board >> 18) != 0):
            return True
        # DIAGONAL \
        if (board & (board >> 8) & (board >> 16) & (board >> 24) != 0):
            return True

class Board:
    """Keeps track of the game.
    Bitboard are stored according to this guideline: https://github.com/denkspuren/BitboardC4/blob/master/BitboardDesign.md.
    We use a bitboard with dimensions (WIDTH by HEIGHT + 1) - the top row is always supposed to be 0 in order to make things like checking for wins possible."""
    def __init__(self):
        self.value = 0
        
   

game = Game()
