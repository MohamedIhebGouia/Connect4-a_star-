# Simple A* search on the game tree for Connect-4 with optional stop_event support.
# stop_event should be a threading.Event instance; if set, the search stops and returns (None, None).
import heapq
from copy import deepcopy
from connect4 import Connect4

class Node:
    def __init__(self, board, to_move, g, h, parent=None, move=None):
        self.board = board
        self.to_move = to_move
        self.g = g
        self.h = h
        self.f = g + h
        self.parent = parent
        self.move = move

    def __lt__(self, other):
        if self.f == other.f:
            return self.h < other.h
        return self.f < other.f

def heuristic_min_plies(board: Connect4, player: str):
    # Même heuristique simple que précédemment
    k = board.k
    opponent = 'O' if player == 'X' else 'X'
    best_moves_needed = None
    cols, rows = board.cols, board.rows
    dirs = [(1,0),(0,1),(1,1),(1,-1)]
    for c in range(cols):
        for r in range(rows):
            for dc, dr in dirs:
                cells = []
                for i in range(k):
                    cc = c + dc*i
                    rr = r + dr*i
                    if 0 <= cc < cols and 0 <= rr < rows:
                        cells.append((cc, rr))
                    else:
                        break
                if len(cells) != k:
                    continue
                skip = False
                count_player = 0
                for (cc, rr) in cells:
                    val = board.cell(cc, rr)
                    if val == opponent:
                        skip = True
                        break
                    if val == player:
                        count_player += 1
                if skip:
                    continue
                moves_needed = k - count_player
                if best_moves_needed is None or moves_needed < best_moves_needed:
                    best_moves_needed = moves_needed
    if best_moves_needed is None:
        return 9999
    if best_moves_needed == 0:
        return 0
    return 2 * best_moves_needed - 1

def reconstruct_path(node):
    path = []
    n = node
    while n is not None and n.move is not None:
        path.append(n.move)
        n = n.parent
    path.reverse()
    return path

def a_star_search(initial_board: Connect4, start_player: str, goal_player: str, max_expansions=5000, stop_event=None):
    """
    A* search on game tree.
    - stop_event: optional threading.Event; if provided and stop_event.is_set() becomes True,
      the function stops early and returns (None, None).
    Returns (path, None) if found, or (None, None) if not found or stopped.
    """
    open_heap = []
    start_h = heuristic_min_plies(initial_board, goal_player)
    start_node = Node(initial_board.clone(), start_player, 0, start_h, parent=None, move=None)
    heapq.heappush(open_heap, (start_node.f, start_node))
    closed = dict()
    expansions = 0

    while open_heap and expansions < max_expansions:
        # check stop condition requested by caller (UI)
        if stop_event is not None and stop_event.is_set():
            # search was cancelled
            return None, None

        _, node = heapq.heappop(open_heap)
        code = node.board.encode()
        if code in closed and closed[code] <= node.g:
            continue
        closed[code] = node.g

        expansions += 1

        for col in node.board.legal_moves():
            # check stop_event inside loop too (finer granularity)
            if stop_event is not None and stop_event.is_set():
                return None, None

            child = node.board.clone()
            try:
                child.drop(col, node.to_move)
            except ValueError:
                continue
            victory = child.check_victory_from_last(col)
            g2 = node.g + 1
            if victory and node.to_move == goal_player:
                child_node = Node(child, 'O' if node.to_move == 'X' else 'X', g2, 0, parent=node, move=(col, node.to_move))
                return reconstruct_path(child_node), None
            h2 = heuristic_min_plies(child, goal_player)
            child_node = Node(child, 'O' if node.to_move == 'X' else 'X', g2, h2, parent=node, move=(col, node.to_move))
            code2 = child.encode()
            if code2 in closed and closed[code2] <= g2:
                continue
            heapq.heappush(open_heap, (child_node.f, child_node))

    return None, None