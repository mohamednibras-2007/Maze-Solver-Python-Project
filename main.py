from importlib.resources import path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import random
import shutil

# -------------------- MAZE --------------------
def generate_maze(size):
    maze = np.array([[0 if random.random() < 0.7 else 1 for _ in range(size)] for _ in range(size)])
    maze[0][0] = 0
    maze[size-1][size-1] = 0
    return maze

# -------------------- DFS SOLVER --------------------
def solve_maze_steps(maze, start, end):
    rows, cols = maze.shape
    visited = [[False]*cols for _ in range(rows)]
    steps = []
    path = []

    def dfs(x, y):
        if x < 0 or y < 0 or x >= rows or y >= cols:
            return False
        if maze[x][y] == 1 or visited[x][y]:
            return False

        visited[x][y] = True
        steps.append((x, y, "visit"))
        path.append((x, y))

        if (x, y) == end:
            return True

        for dx, dy in [(-1,0),(1,0),(0,1),(0,-1)]:
            if dfs(x+dx, y+dy):
                return True

        steps.append((x, y, "backtrack"))
        path.pop()
        return False

    dfs(start[0], start[1])
    return steps, path

# -------------------- GAME CLASS --------------------
class MazeGame:
    def __init__(self, maze):
        self.maze = maze
        self.size = len(maze)
        self.player = [0, 0]
        self.goal = [self.size-1, self.size-1]
        self.path = [(0,0)]

        self.fig, self.ax = plt.subplots()
        self.fig.canvas.mpl_connect('key_press_event', self.on_key)

        self.draw()

    def draw(self):
        self.ax.clear()
        grid = self.maze.copy()

        for x,y in self.path:
            grid[x][y] = 2

        px, py = self.player
        gx, gy = self.goal

        grid[px][py] = 3
        grid[gx][gy] = 4

        self.ax.imshow(grid, cmap='tab10')

        # grid lines → maze feel
        self.ax.set_xticks(np.arange(-.5, self.size, 1), minor=True)
        self.ax.set_yticks(np.arange(-.5, self.size, 1), minor=True)
        self.ax.grid(which="minor", color="black", linestyle='-', linewidth=1)

        self.ax.set_title("🎮 Maze Game | W/A/S/D or Arrows | B = Back")
        self.ax.axis("off")
        plt.draw()

    def on_key(self, event):
        moves = {
            'w':(-1,0),'s':(1,0),'a':(0,-1),'d':(0,1),
            'up':(-1,0),'down':(1,0),'left':(0,-1),'right':(0,1)
        }

        key = event.key.lower()

        if key == 'b':
            if len(self.path) > 1:
                self.path.pop()
                self.player = list(self.path[-1])
                self.draw()
            return

        if key not in moves:
            return

        dx, dy = moves[key]
        nx, ny = self.player[0]+dx, self.player[1]+dy

        if 0 <= nx < self.size and 0 <= ny < self.size:
            if self.maze[nx][ny] == 0:
                self.player = [nx, ny]
                self.path.append((nx, ny))

                if self.player == self.goal:
                    print("🎉 You WON!")
                    print("Path:", self.path)

                self.draw()

# -------------------- AUTO VISUAL --------------------
def animate_solution(maze, steps, final_path, end):
    fig, ax = plt.subplots()

    def update(frame):
        ax.clear()
        grid = maze.copy()

        # apply steps till current frame
        for i in range(min(frame, len(steps))):
            x, y, state = steps[i]
            if state == "visit":
                grid[x][y] = 2
            elif state == "backtrack":
                grid[x][y] = 3

        # highlight final path ONLY at end
        if frame >= len(steps):
            for x, y in final_path:
                grid[x][y] = 4

        # ALWAYS highlight goal
        gx, gy = end
        grid[gx][gy] = 5

        ax.imshow(grid, cmap='tab10')
        ax.set_title("DFS Visualization")
        ax.axis("off")

    ani = animation.FuncAnimation(
        fig,
        update,
        frames=len(steps) + 10,   # slight buffer only
        interval=200,
        repeat=False             # 🔥 IMPORTANT
    )

    plt.show()

# -------------------- PRINT PATH --------------------
def print_path(path):
    if not path:
        print("❌ No path found")
        return

    formatted = " -> ".join(f"({x},{y})" for x, y in path)
    print("\n✅ PATH FOUND:")
    print(formatted)
    print("Length:", len(path))

# -------------------- MENU --------------------
def main():
    width = shutil.get_terminal_size().columns
    print("="*width)
    print("🧩 MAZE SOLVER".center(width))
    print("="*width)
    print("1. Default Maze")
    print("2. Random Maze")

    choice = input("Enter: ")

    if choice == "2":
        size = int(input("Enter size (5-10): ") or 5)
        maze = generate_maze(size)
    else:
        maze = np.array([
            [0,0,0,1],
            [1,0,1,0],
            [0,0,0,0],
            [1,0,1,0]
        ])

    start = (0,0)
    end = (len(maze)-1, len(maze)-1)

    print("\nChoose Mode:")
    print("1. Play Game 🎮")
    print("2. Auto Solve 🔍")

    mode = input("Enter: ")

    if mode == "1":
        game = MazeGame(maze)
        plt.show()
    else:
        steps, path = solve_maze_steps(maze, start, end)

        if not path:
            print("❌ No solution")
        else:
            print_path(path)
            print("\n📊 Stats:")
            print("Steps taken:", len(steps))
            print("Path length:", len(path))
            animate_solution(maze, steps, path, end)

# -------------------- RUN --------------------
if __name__ == "__main__":
    main()