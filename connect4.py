#La logique du jeu Connect4 (6 Lignes 7 Colonnes)
from copy import deepcopy

from pygame.draw_py import draw_line


class Connect4:
    def __init__(self, cols=7, rows=6, k=4):
        self.cols = cols
        self.rows = rows
        self.k = k
        # board[col] is a list bottom->top with 'X', 'O' or absent
        self.board = [[] for _ in range(cols)]

    def clone(self):
        new = Connect4(self.cols, self.rows, self.k)
        new.board = [col[:] for col in self.board]
        return new

    def drop(self, col, player):
        """Drop player's piece in column col (0-indexed). Raises if column full."""
        if col < 0 or col >= self.cols:
            raise IndexError("COL out of range")
        if len(self.board[col]) >= self.rows:
            raise ValueError("Column full")
        self.board[col].append(player)

    def legal_moves(self):
        """Return list of column incidces that are not full."""
        return [c for c in range(self.cols) if len(self.board[c]) < self.rows]

    def is_full(self):
        return all(len(col) >= self.rows for col in self.board)

    def cell(self, col, row):
        """Return cell content at (col, row). row 0 is bottom. None if empty."""
        if row < len(self.board[col]):
            return self.board[col][row]
        return None

    def check_victory_from_last(self, col):
        """check if the last piece placed in column col makes a k-in-a-row"""
        if len(self.board[col]) == 0:
            return False
        player = self.board[col][-1]
        r = len(self.board[col]) - 1
        k = self.k
        directions = [(1,0),(0,1),(1,1),(1,-1)]
        for dc, dr in directions:
            count = 1
            #forward directions
            c, rr = col + dc, r + dr
            while 0 <= c < self.cols and 0 <= rr < self.rows and self.cell(c, rr) == player:
                count += 1
                c += dc; rr += dr
            # backward direction
            c, rr = col - dc, r - dr
            while 0 <= c < self.cols and 0 <= rr < self.rows and self.cell(c, rr) == player:
                count += 1
                c -= dc; rr -= dr

            if count >=k:
                return True
        return False

    def encode(self):
        """Deterministic encoding for hashing/visited setes."""
        return tuple(tuple(col) for col in self.board)

    def pretty(self):
        """return a string of the board, top row first."""
        rows = []
        for r in reversed(range(self.rows)):
            row = []
            for c in range(self.cols):
                v = self.cell(c, r)
                row.append(v if v is not None else '.')
            rows.append(' '.join(row))
        return '\n'.join(rows)

    def __str__(self):
        return self.pretty()