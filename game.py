from ai import chooseAction, doAction

playerAx = 4
playerAy = 0
playerBx = 4
playerBy = 8
playerAgoals = [(0, 8), (1, 8), (2, 8), (3, 8), (4, 8), (5, 8), (6, 8), (7, 8), (8, 8)]
playerBgoals = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (7, 0), (8, 0)]

class Vertex:
    def __init__(self, x, y, graph):
        self.name = (x, y)
        self.connections = set()
        self.housing = False
        self.graph = graph

class Graph:
    def __init__(self, x, y):
        self.vertices = {}
        self.width = x
        self.height = y
        self.wallAnchors = set()
        for i in range(x):
            for j in range(y):
                self.vertices[(i, j)] = Vertex(i, j, self)
                for ni, nj in ((i-1, j), (i+1, j), (i, j-1), (i, j+1)):
                    if 0 <= ni < x and 0 <= nj < y:
                        self.vertices[(i, j)].connections.add((ni, nj))
        self.players = []
        self.trenches = set()
        for i in range(x - 1):
            for j in range(y - 1):
                self.trenches.add(((i, j), "h"))
                self.trenches.add(((i, j), "v"))
    def wallEdges(self, x, y, orientation):
        # form a cross centered on the top right corner of the tile
        if orientation == "h":
            return [((x, y), (x, y+1)), ((x+1, y), (x+1, y+1))]
        else:
            return [((x, y), (x+1, y)), ((x, y+1), (x+1, y+1))]
    def placeWall(self, x, y, orientation):
        if orientation not in ("h", "v"):
            print("unknown orientation")
            return False
        if not (0 <= x < self.width - 1 and 0 <= y < self.height - 1):
            print("out of bounds wall")
            return False
        if (x, y) in self.wallAnchors: # the cross formation can't be completed
            print("overlapping wall: cross error")
            return False

        edges = self.wallEdges(x, y, orientation)
        if any(b not in self.vertices[a].connections for a, b in edges):
            print("overlapping wall: overlapping same orientation error")
            return False # this edge case occurs if an orientation is placed next to another of the same adjacently

        for a, b in edges:
            self.vertices[a].connections.remove(b)
            self.vertices[b].connections.remove(a)

        if not all(self.DFS(p.vertex.name, p.goals) for p in self.players):
            for a, b in edges:              # undo
                self.vertices[a].connections.add(b)
                self.vertices[b].connections.add(a)
            print("someone's game is fucked error")
            return False

        self.wallAnchors.add((x, y))
        # eliminate the cross formation cases
        gone = {((x, y), "h"), ((x, y), "v")}
        # eliminate the same orientation overlapping edge case
        if orientation == "h":
            gone |= {((x - 1, y), "h"), ((x + 1, y), "h")}
        else:
            gone |= {((x, y - 1), "v"), ((x, y + 1), "v")}
        removed = gone & self.trenches
        self.trenches -= removed
        return removed
    def DFS(self, start, ends):
        stack, seen = [start], {start}
        while stack:
            current = stack.pop()
            if current in ends:
                return True
            for nxt in self.vertices[current].connections - seen:
                seen.add(nxt)
                stack.append(nxt)
        return False
    def printBoard(self):
        marks = {p.vertex.name: letter for p, letter in zip(self.players, "AB")}
        border = "   " + "+---" * self.width + "+"
        print(border)
        for y in range(self.height - 1, -1, -1):
            row = f"{y:2} |"
            below = "   +"
            for x in range(self.width):
                links = self.vertices[(x, y)].connections
                row += f" {marks.get((x, y), '.')} "
                row += " " if (x + 1, y) in links else "|"
                below += ("   " if (x, y - 1) in links else "---") + "+"
            print(row)
            if y > 0:
                print(below)
        print(border)
        print("    " + "".join(f" {x}  " for x in range(self.width)))

class Player:
    def __init__(self, graph, positionX, positionY, goals):
        self.vertex = graph.vertices[(positionX, positionY)]
        self.vertex.housing = True
        self.barricades = 10
        self.goals = goals
        graph.players.append(self)

    def legalMoves(self):
        graph = self.vertex.graph
        here = self.vertex.name
        moves = set()
        for step in self.vertex.connections:
            neighbor = graph.vertices[step]
            if not neighbor.housing:
                moves.add(step)
                continue
            behind = (2 * step[0] - here[0], 2 * step[1] - here[1])
            if behind in neighbor.connections:
                moves.add(behind)                        # straight jump
            else:
                moves |= neighbor.connections - {here}   # side jumps
        return moves

    def makeMove(self, tile):
        if tile not in self.legalMoves():
            print(f"{tile} is not a valid move")
            return False
        self.vertex.housing = False
        self.vertex = self.vertex.graph.vertices[tile]
        self.vertex.housing = True
        return True

    def makeBarricade(self, anchor, orientation):
        if self.barricades <= 0:
            print("No barricades left to place")
            return False
        removed = self.vertex.graph.placeWall(anchor[0], anchor[1], orientation)
        if not removed:
            return False
        self.barricades -= 1
        return removed

def readTile(prompt):
    while True:
        words = input(prompt).split()
        if words == ["back"]:
            return None
        if len(words) == 2 and all(w.isdigit() for w in words):
            return (int(words[0]), int(words[1]))
        print('type two numbers like "4 1", or "back"')

def game():
    graph = Graph(9, 9)
    playerA = Player(graph, playerAx, playerAy, playerAgoals)
    playerB = Player(graph, playerBx, playerBy, playerBgoals)
    current, other = playerA, playerB
    while True:
        try:
            aiAsk = int(input(f"Play against AI? 0 for no, >0 for difficulty: ").strip())
            if aiAsk >= 0:
                break
            print("Try a non-negative integer")
        except:
            print("Try an integer")
    while True:
        swap = input("Who goes first? (A/B): ").strip().upper()
        if swap == "A":
            break
        elif swap == "B":
            current, other = other, current
            break
        print("Try again")
    while True:
        graph.printBoard()
        name = "A" if current is playerA else "B"
        if aiAsk > 0 and current is playerB:
            action = chooseAction(playerB, playerA, aiAsk)
            doAction(action)
            print("AI plays", action[1], action[2])
        else:
            command = input(f"Player {name}, type intention: ").strip().lower()
            match command:
                case "movement":
                    print("Legal moves:", sorted(current.legalMoves()))
                    tile = readTile("Tile (x y): ")
                    if tile is None or not current.makeMove(tile):
                        continue
                case "barricade":
                    orientation = input(f"{current.barricades} barricades remain; h, v or back: ").strip().lower()
                    if orientation not in ("h", "v"):
                        continue
                    anchor = readTile("Anchor (x y): ")
                    if anchor is None or not current.makeBarricade(anchor, orientation):
                        continue
                case _:
                    print('type "movement" or "barricade"')
                    continue
        if current.vertex.name in current.goals:
            graph.printBoard()
            print(f"Player {name} has won")
            break
        current, other = other, current

if __name__ == "__main__":
    game()