import time

import streamlit as st

from water_jug_fixed import ALGORITHMS, is_possible

OPERATIONS = [
    "Fill Jug 1", "Fill Jug 2", "Empty Jug 1", "Empty Jug 2",
    "Pour Jug 1 -> Jug 2", "Pour Jug 2 -> Jug 1",
]

st.set_page_config(page_title="Water Jug Problem", page_icon="💧")
st.title("💧 Water Jug Problem")
st.caption("Searching | Optimization | Learning")

with st.expander("The 6 Operations"):
    for i, op in enumerate(OPERATIONS, 1):
        st.write(f"{i}. {op}")

c1, c2, c3 = st.columns(3)
cap1 = int(c1.number_input("Jug 1 Capacity", 1, 100, 4))
cap2 = int(c2.number_input("Jug 2 Capacity", 1, 100, 3))
target = int(c3.number_input("Required Amount", 0, 100, 2))

names = {name: func for name, func in ALGORITHMS.values()}
choice = st.selectbox("Algorithm", list(names) + ["Compare all"])

if st.button("Solve", type="primary"):
    if not is_possible(cap1, cap2, target):
        st.error("No Solution Possible!")
    elif choice == "Compare all":
        rows = []
        for name, func in names.items():
            t0 = time.time()
            path, info = func(cap1, cap2, target)
            rows.append({
                "Algorithm": name,
                "Steps": None if path is None else len(path),
                "Expanded/Q-size": info,
                "Time (s)": round(time.time() - t0, 4),
            })
        best = min(r["Steps"] for r in rows if r["Steps"] is not None)
        for r in rows:
            r["Optimal?"] = "No solution" if r["Steps"] is None else ("Yes" if r["Steps"] == best else "No")
        st.table(rows)
    else:
        path = names[choice](cap1, cap2, target)[0]
        if path is None:
            st.warning(f"{choice} could not find a solution. Try BFS.")
        else:
            st.success(f"Number of Steps: {len(path)}")
            rows = [{"Step": 0, "Operation": "Start", "Jug 1": "0L", "Jug 2": "0L"}]
            for i, (action, (x, y)) in enumerate(path, 1):
                rows.append({"Step": i, "Operation": action, "Jug 1": f"{x}L", "Jug 2": f"{y}L"})
            st.table(rows)
