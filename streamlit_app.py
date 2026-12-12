import time

import streamlit as st

from water_jug_fixed import ALGORITHMS, is_possible, successors

OPERATIONS = [
    "Fill Jug 1", "Fill Jug 2", "Empty Jug 1", "Empty Jug 2",
    "Pour Jug 1 -> Jug 2", "Pour Jug 2 -> Jug 1",
]

st.set_page_config(page_title="Water Jug Problem", page_icon="💧", layout="wide")

st.markdown("""
<style>
.hero {background: linear-gradient(135deg, #0f4c81, #1ca7ec); color: white;
       padding: 28px; border-radius: 18px; text-align: center; margin-bottom: 20px;}
.hero h1 {color: white; margin: 0; padding: 0;}
.hero p {margin: 8px 0 0; opacity: .9;}
.jugs {display: flex; justify-content: center; align-items: flex-end; gap: 60px; margin: 16px 0;}
.jug-box {text-align: center;}
.jug {width: 110px; border: 4px solid #8aa4b8; border-top: none; border-radius: 0 0 22px 22px;
      display: flex; align-items: flex-end; overflow: hidden; background: rgba(138,164,184,.12);}
.water {width: 100%; background: linear-gradient(180deg, #5fd0ff, #1479c9);}
.label {font-weight: 700; margin-top: 8px;}
</style>
<div class="hero">
  <h1>💧 Water Jug Problem</h1>
  <p>Searching · Optimization · Learning</p>
</div>
""", unsafe_allow_html=True)


def draw_jugs(x, y, cap1, cap2, box=st):
    html = '<div class="jugs">'
    biggest = max(cap1, cap2)
    for name, amount, cap in (("Jug 1", x, cap1), ("Jug 2", y, cap2)):
        height = 90 + 110 * cap / biggest
        html += (
            f'<div class="jug-box"><div class="jug" style="height:{height:.0f}px">'
            f'<div class="water" style="height:{100 * amount / cap:.0f}%"></div></div>'
            f'<div class="label">{name}: {amount}L / {cap}L</div></div>'
        )
    box.markdown(html + "</div>", unsafe_allow_html=True)


def load_example(cap1, cap2, target):
    st.session_state.update(cap1=cap1, cap2=cap2, target=target)
    st.session_state["solved"] = (cap1, cap2, target, st.session_state.get("choice", "BFS"))


def state_graph(path, cap1, cap2):
    """DOT picture of the state space, with the solution path highlighted."""
    start = (0, 0)
    seen, queue, tree = {start}, [start], []
    for state in queue:  # the list grows while we walk it (BFS)
        for _, nxt in successors(state, cap1, cap2):
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
                tree.append((state, nxt))

    route = [start] + [s for _, s in path]
    route_edges = list(zip(route, route[1:]))
    full = len(seen) <= 40  # a bigger graph is unreadable
    nodes = queue if full else route

    name = lambda s: f'"({s[0]}, {s[1]})"'
    dot = ['digraph { rankdir=TB; bgcolor="white";',
           'node [shape=circle, style=filled, fillcolor="#e8eef3", fontsize=11];']
    for n in nodes:
        color = "#f4a261" if n == start else "#57cc99" if n == route[-1] else "#8ecdf5" if n in route else "#e8eef3"
        dot.append(f'{name(n)} [fillcolor="{color}"];')
    for i, (a, b) in enumerate(route_edges, 1):
        dot.append(f'{name(a)} -> {name(b)} [color="#1479c9", penwidth=3, label="{i}"];')
    if full:
        for a, b in tree:
            if (a, b) not in route_edges:
                dot.append(f'{name(a)} -> {name(b)} [color="#b8c4cc"];')
    return "\n".join(dot) + "}", full


with st.sidebar:
    st.header("⚙️ Settings")
    for key, value in (("cap1", 4), ("cap2", 3), ("target", 2)):
        st.session_state.setdefault(key, value)
    st.write("Ready examples:")
    st.button("(4, 3, 2) Basic", on_click=load_example, args=(4, 3, 2))
    st.button("(5, 3, 2) DFS is longer", on_click=load_example, args=(5, 3, 2))
    st.button("(4, 2, 3) No solution", on_click=load_example, args=(4, 2, 3))
    cap1 = int(st.number_input("Jug 1 Capacity", 1, 100, key="cap1"))
    cap2 = int(st.number_input("Jug 2 Capacity", 1, 100, key="cap2"))
    target = int(st.number_input("Required Amount", 0, 100, key="target"))
    names = {name: func for name, func in ALGORITHMS.values()}
    choice = st.selectbox("Algorithm", list(names) + ["Compare all"], key="choice")
    solve = st.button("🚀 Solve", type="primary")
    with st.expander("The 6 Operations"):
        for i, op in enumerate(OPERATIONS, 1):
            st.write(f"{i}. {op}")

# Remember the request so the result stays while the step slider moves
inputs = (cap1, cap2, target, choice)
if solve:
    st.session_state["solved"] = inputs

if st.session_state.get("solved") != inputs:
    draw_jugs(0, 0, cap1, cap2)
    st.info("Choose the values from the side menu, then press Solve.")
elif not is_possible(cap1, cap2, target):
    st.error("No Solution Possible!")
elif choice == "Compare all":
    rows = []
    for name, func in names.items():
        t0 = time.perf_counter()
        path, info = func(cap1, cap2, target)
        rows.append({
            "Algorithm": name,
            "Steps": None if path is None else len(path),
            "Expanded/Q-size": info,
            "Time (ms)": f"{(time.perf_counter() - t0) * 1000:.3f}",
        })
    best = min(r["Steps"] for r in rows if r["Steps"] is not None)
    for r in rows:
        r["Optimal?"] = "❌ No solution" if r["Steps"] is None else ("✅ Yes" if r["Steps"] == best else "❌ No")
    st.subheader("📊 Comparison")
    st.table(rows)
    st.bar_chart({"Algorithm": [r["Algorithm"] for r in rows],
                  "Steps": [r["Steps"] or 0 for r in rows]}, x="Algorithm", y="Steps")
else:
    t0 = time.perf_counter()
    path = names[choice](cap1, cap2, target)[0]
    elapsed = (time.perf_counter() - t0) * 1000
    if path is None:
        st.warning(f"{choice} could not find a solution. Try BFS.")
    else:
        states = [("Start", (0, 0))] + path
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Algorithm", choice)
        m2.metric("Steps", len(path))
        m3.metric("Target", f"{target}L")
        m4.metric("Time", f"{elapsed:.3f} ms")

        step = 0
        play = False
        if path:
            step = st.slider("Move to see each step", 0, len(path), len(path),
                             key=f"step-{inputs}")
            play = st.button("▶ Play")
        screen = st.empty()
        frames = range(len(states)) if play else [step]
        for i in frames:
            action, (x, y) = states[i]
            with screen.container():
                st.markdown(f"#### Step {i}: {action}")
                draw_jugs(x, y, cap1, cap2)
            if play:
                time.sleep(min(1.0, 20 / len(states)))

        tree_col, table_col = st.columns(2)
        with tree_col:
            st.subheader("🌳 State Space Graph")
            dot, full = state_graph(path, cap1, cap2)
            st.graphviz_chart(dot)
            st.caption("🟠 Start · 🟢 Goal · 🔵 Solution path (numbers = step order)")
            if not full:
                st.caption("Too many states, so only the solution path is shown.")
        with table_col:
            st.subheader("📋 Solution Steps")
            st.table([
                {"Step": i, "Operation": a, "Jug 1": f"{s[0]}L", "Jug 2": f"{s[1]}L"}
                for i, (a, s) in enumerate(states)
            ])
