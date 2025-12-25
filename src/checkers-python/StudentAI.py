#The following part should be completed by students.
#Students can modify anything except the class name and exisiting functions and varibles.
import math
import random
from BoardClasses import Board, Move


class StudentAI():

    def __init__(self, col, row, p):
        self.col = col
        self.row = row
        self.p = p
        self.board = Board(col, row, p)
        self.board.initialize_game()
        self.color = ''
        self.opponent = {1: 2, 2: 1}
        self.color = 2


        self.simulations = 250 
        self.C = 1.4

    
    class Node:
        """
        Added a helper Node class for MCTS. A node holds the parent, move (Move obj), and turn info.
        Keeps track of the node's children
        """
        def __init__(self, parent, move, maker, to_move):
            self.parent = parent      # parent node
            self.move = move          # Move object leading to this node
            self.maker = maker        # player who played move
            self.to_move = to_move    # player to move at this node
            self.children = []
            self.unexpanded = None    
            self.visits = 0
            self.wins = 0             

        def fully_expanded(self):
            return self.unexpanded is not None and len(self.unexpanded) == 0

        def best_ucb(self, C):
            """Returns the best child of the node using UCB (upper confidence bound)"""
            best = None
            best_score = -1e18
            for c in self.children:
                if c.visits == 0:
                    score = float('inf')
                else:
                    exploit = c.wins / c.visits
                    explore = C * math.sqrt(math.log(self.visits) / c.visits)
                    score = exploit + explore
                if score > best_score:
                    best_score = score
                    best = c
            return best

    
    def get_all_moves(self, player):
        raw = self.board.get_all_possible_moves(player)  
        flat = []
        for group in raw:
            for m in group:
                flat.append(m)
        return flat


    def simulate_random_game(self, player):
        seq = []
        cur = player
        turn_count = 0  
        MAX_TURNS = 100 

        while turn_count < MAX_TURNS: 
            moves = self.get_all_moves(cur)
            if len(moves) == 0:
                winner = self.opponent[cur]
                break
            
            mv = random.choice(moves)
            self.board.make_move(mv, cur)
            seq.append((mv, cur))
            cur = self.opponent[cur]
            turn_count += 1
        else:
            winner = 0 # 

        for _ in seq:
            self.board.undo()

        return winner


    def mcts_search(self):
        root_player = self.color

        root = StudentAI.Node(parent=None, move=None, maker=None, to_move=root_player)
        root.unexpanded = self.get_all_moves(root.to_move)


        for _ in range(self.simulations):
            node = root
            applied = []

            # select the best move
            while node.fully_expanded() and len(node.children) > 0:
                nxt = node.best_ucb(self.C)
                # apply its move
                if nxt.move is not None:
                    self.board.make_move(nxt.move, nxt.maker)
                    applied.append((nxt.move, nxt.maker))
                node = nxt

            # expand the node to see next moves
            if node.unexpanded is None:
                node.unexpanded = self.get_all_moves(node.to_move)

            if len(node.unexpanded) > 0:
                mv = node.unexpanded.pop()
                self.board.make_move(mv, node.to_move)
                applied.append((mv, node.to_move))

                maker = node.to_move
                next_player = self.opponent[maker]

                child = StudentAI.Node(
                    parent=node,
                    move=mv,
                    maker=maker,
                    to_move=next_player
                )
                node.children.append(child)
                node = child

            
            winner = self.simulate_random_game(node.to_move)

            cur = node
            while cur is not None:
                cur.visits += 1
                if winner == root_player:
                    cur.wins += 1
                elif winner == 0: # If it was a draw
                    cur.wins += 0.5   
                
                cur = cur.parent

            # undo applied moves
            for _ in applied:
                self.board.undo()

        # choose best child by visits
        if len(root.children) == 0:
            return None

        best = max(root.children, key=lambda c: c.visits)
        return best.move

    def get_move(self, move):
        if len(move) != 0:

            self.board.make_move(move, self.opponent[self.color])
        else:

            self.color = 1

        best = self.mcts_search()

        if best is None:
            return best

        self.board.make_move(best, self.color)
        return best
