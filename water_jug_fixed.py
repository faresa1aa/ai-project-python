import heapq
import random
import time
from collections import deque
from math import gcd


# ==============================
# Water Jug Operations
# ==============================
def successors(state, cap1, cap2):
    x, y = state
    moves = []

    moves.append(("Fill Jug 1", (cap1, y)))
    moves.append(("Fill Jug 2", (x, cap2)))
    moves.append(("Empty Jug 1", (0, y)))
    moves.append(("Empty Jug 2", (x, 0)))

    amount = min(x, cap2 - y)
    moves.append((f"Pour Jug 1 -> Jug 2 ({amount}L)", (x - amount, y + amount)))

    amount = min(y, cap1 - x)
    moves.append((f"Pour Jug 2 -> Jug 1 ({amount}L)", (x + amount, y - amount)))

    return [(a, s) for a, s in moves if s != state]


def is_goal(state, target):
    x, y = state
    return x == target or y == target


def is_possible(cap1, cap2, target):
    if target > max(cap1, cap2):
        return False
    if target % gcd(cap1, cap2) != 0:
        return False
    return True


# ==============================
# 1) SEARCHING: BFS and DFS
# (each returns: path, number of expanded states)
# ==============================
def bfs(cap1, cap2, target):
    start = (0, 0)
    queue = deque([(start, [])])
    visited = {start}
    expanded = 0

    while queue:
        state, path = queue.popleft()
        expanded += 1
        if is_goal(state, target):
            return path, expanded
        for action, new_state in successors(state, cap1, cap2):
            if new_state not in visited:
                visited.add(new_state)
                queue.append((new_state, path + [(action, new_state)]))
    return None, expanded


def dfs(cap1, cap2, target):
    start = (0, 0)
    stack = [(start, [])]
    visited = {start}
    expanded = 0

    while stack:
        state, path = stack.pop()
        expanded += 1
        if is_goal(state, target):
            return path, expanded
        for action, new_state in successors(state, cap1, cap2):
            if new_state not in visited:
                visited.add(new_state)
                stack.append((new_state, path + [(action, new_state)]))
    return None, expanded


# ==============================
# 2) OPTIMIZATION: A* Search
# f(n) = g(n) + h(n), g = steps so far, h = admissible heuristic
# h = 0 at goal, 1 if the goal is one move away, otherwise 2
# (never overestimates, so A* returns an optimal solution)
# ==============================
def heuristic(state, cap1, cap2, target):
    if is_goal(state, target):
        return 0
    for _, s in successors(state, cap1, cap2):
        if is_goal(s, target):
            return 1
    return 2


def a_star(cap1, cap2, target):
    start = (0, 0)
    counter = 0  # tie-breaker for the heap
    heap = [(heuristic(start, cap1, cap2, target), 0, counter, start, [])]
    best_g = {start: 0}
    expanded = 0

    while heap:
        f, g, _, state, path = heapq.heappop(heap)
        if g > best_g.get(state, float("inf")):
            continue
        expanded += 1
        if is_goal(state, target):
            return path, expanded
        for action, new_state in successors(state, cap1, cap2):
            new_g = g + 1
            if new_g < best_g.get(new_state, float("inf")):
                best_g[new_state] = new_g
                counter += 1
                h = heuristic(new_state, cap1, cap2, target)
                heapq.heappush(
                    heap,
                    (new_g + h, new_g, counter, new_state, path + [(action, new_state)]),
                )
    return None, expanded


# ==============================
# 3) LEARNING: Q-Learning
# state = (x, y), actions = the 6 operations
# reward: +100 at goal, -1 per step
# ==============================
def q_learning(cap1, cap2, target, episodes=5000, alpha=0.5, gamma=0.9,
               eps_start=1.0, eps_end=0.05, max_steps=100, seed=42):
    random.seed(seed)
    Q = {}

    for ep in range(episodes):
        eps = max(eps_end, eps_start * (1 - ep / (episodes * 0.8)))
        state = (0, 0)
        for _ in range(max_steps):
            acts = successors(state, cap1, cap2)
            if random.random() < eps:
                action, nxt = random.choice(acts)
            else:
                best = max(Q.get((state, a), 0) for a, _ in acts)
                action, nxt = random.choice(
                    [(a, s) for a, s in acts if Q.get((state, a), 0) == best]
                )

            reward = 100 if is_goal(nxt, target) else -1
            if is_goal(nxt, target):
                future = 0
            else:
                future = max(Q.get((nxt, a), 0) for a, _ in successors(nxt, cap1, cap2))
            old = Q.get((state, action), 0)
            Q[(state, action)] = old + alpha * (reward + gamma * future - old)

            state = nxt
            if is_goal(state, target):
                break
    return Q


def extract_policy_path(Q, cap1, cap2, target, max_steps=100):
    """Follow the learned greedy policy from (0, 0)."""
    state = (0, 0)
    path = []
    seen = {state}
    for _ in range(max_steps):
        if is_goal(state, target):
            return path
        acts = successors(state, cap1, cap2)
        action, nxt = max(acts, key=lambda a: Q.get((state, a[0]), 0))
        if nxt in seen:  # loop: the policy did not converge
            return None
        seen.add(nxt)
        path.append((action, nxt))
        state = nxt
    return path if is_goal(state, target) else None


def learning_solver(cap1, cap2, target):
    Q = q_learning(cap1, cap2, target)
    path = extract_policy_path(Q, cap1, cap2, target)
    return path, len(Q)  # second value = size of Q-table


# ==============================
# Display
# ==============================
ALGORITHMS = {
    "1": ("BFS", bfs),
    "2": ("DFS", dfs),
    "3": ("A*", a_star),
    "4": ("Q-Learning", learning_solver),
}


def display_operations():
    print("\nThe 6 Operations:")
    print("-" * 40)
    print("1. Fill Jug 1")
    print("2. Fill Jug 2")
    print("3. Empty Jug 1")
    print("4. Empty Jug 2")
    print("5. Pour Jug 1 -> Jug 2")
    print("6. Pour Jug 2 -> Jug 1")
    print("-" * 40)


def display_solution(path, algorithm):
    print("\n=======================================")
    print("Solution using:", algorithm)
    print("Number of Steps:", len(path))
    print("=======================================")

    print(f"\n{'Step':<8}{'Operation':<32}{'Jug 1':<10}{'Jug 2'}")
    print("-" * 60)
    print(f"{0:<8}{'Start':<32}{'0L':<10}{'0L'}")

    for i, (action, state) in enumerate(path, 1):
        x, y = state
        print(f"{i:<8}{action:<32}{str(x) + 'L':<10}{str(y) + 'L'}")

    print("-" * 60)
    x, y = path[-1][1] if path else (0, 0)
    print(f"Final Result: Jug 1 = {x}L, Jug 2 = {y}L")


def compare_all(cap1, cap2, target):
    print("\n================ COMPARISON ================")
    print(f"{'Algorithm':<14}{'Steps':<8}{'Expanded/Q-size':<18}{'Time (s)':<10}{'Optimal?'}")
    print("-" * 60)

    results = {}
    for name, func in [(n, f) for n, f in ALGORITHMS.values()]:
        t0 = time.time()
        path, info = func(cap1, cap2, target)
        dt = time.time() - t0
        results[name] = (path, info, dt)

    best = min(len(p) for p, _, _ in results.values() if p is not None)
    for name, (path, info, dt) in results.items():
        if path is None:
            print(f"{name:<14}{'-':<8}{info:<18}{dt:<10.4f}{'No solution'}")
        else:
            opt = "Yes" if len(path) == best else "No"
            print(f"{name:<14}{len(path):<8}{info:<18}{dt:<10.4f}{opt}")
    print("-" * 60)


# ==============================
# Main Program
# ==============================
def main():
    print("================================")
    print("       WATER JUG PROBLEM")
    print("  Searching | Optimization | Learning")
    print("================================")

    try:
        cap1 = int(input("Enter Jug 1 Capacity: "))
        cap2 = int(input("Enter Jug 2 Capacity: "))
        target = int(input("Enter Required Amount: "))
    except ValueError:
        print("Invalid input! Please enter whole numbers.")
        return

    if cap1 <= 0 or cap2 <= 0 or target < 0:
        print("Invalid input!")
        return

    if not is_possible(cap1, cap2, target):
        print("\nNo Solution Possible!")
        return

    display_operations()

    print("\nChoose Algorithm:")
    print("1. BFS         (Searching)")
    print("2. DFS         (Searching)")
    print("3. A*          (Optimization)")
    print("4. Q-Learning  (Learning)")
    print("5. Compare all")
    choice = input("Your Choice: ").strip()

    if choice == "5":
        compare_all(cap1, cap2, target)
    elif choice in ALGORITHMS:
        name, func = ALGORITHMS[choice]
        path, _ = func(cap1, cap2, target)
        if path is None:
            print(f"\n{name} could not find a solution.")
        else:
            display_solution(path, name)
    else:
        print("Invalid choice!")


if __name__ == "__main__":
    main()
