from collections import deque

# format is:
# player, actionType, (a separate tuple for that action type)
# movementTuple: oldposition
# barricadeTuple: ((tile), orientation)
undoStack = []

def BFS(graph, player):
        start = player.vertex.name
        queue, seen = deque([(start, 0)]), {start}
        while queue:
            current, depth = queue.popleft()
            if current in player.goals:
                return depth
            for nxt in graph.vertices[current].connections - seen:
                seen.add(nxt)
                queue.append((nxt, depth + 1))
        return -1

def getActions(player):
    actions = []
    for tile in player.legalMoves():
        actions.append((player, "movement", tile))
    if player.barricades > 0:
        for wall in player.vertex.graph.trenches:
            actions.append((player, "barricade", wall))
    return actions

def doAction(action):
    player, intent, data = action
    if intent == "movement":
        oldPos = player.vertex.name
        if player.makeMove(data):
            undoStack.append((player, "movement", oldPos))
            return True
    elif intent == "barricade":
        removed = player.makeBarricade(data[0], data[1])
        if removed:
            undoStack.append((player, "barricade", (data[0], data[1], removed)))
            return True

def undoAction():
    player, intent, data = undoStack.pop()
    if intent == "movement":
        player.vertex.housing = False
        player.vertex = player.vertex.graph.vertices[data]
        player.vertex.housing = True
        return True
    elif intent == "barricade":
        player.barricades += 1
        edges = player.vertex.graph.wallEdges(data[0][0], data[0][1], data[1])
        for a, b in edges:
            player.vertex.graph.vertices[a].connections.add(b)
            player.vertex.graph.vertices[b].connections.add(a)
        player.vertex.graph.wallAnchors.remove(data[0])
        player.vertex.graph.trenches |= data[2]
        return True