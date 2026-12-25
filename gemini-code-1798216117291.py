import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from uuid import uuid4
import streamlit as st

st.set_page_config(page_title="MyLife AI", page_icon="🧭", layout="wide")

DATA_DIR = Path("data/default_user")
DATA_DIR.mkdir(parents=True, exist_ok=True)


def read_list(name: str) -> list[dict]:
    p = DATA_DIR / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def write_list(name: str, items: list[dict]) -> None:
    p = DATA_DIR / f"{name}.json"
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(items, indent=2), encoding="utf-8")
    tmp.replace(p)


st.title("MyLife AI")
tab1, tab2, tab3 = st.tabs(["Tasks", "Expenses", "Journal"])

with tab1:
    tasks = read_list("tasks")
    with st.form("task_form", clear_on_submit=True):
        title = st.text_input("Task")
        if st.form_submit_button("Add") and title.strip():
            tasks.append({"id": str(uuid4()), "title": title.strip(), "done": False})
            write_list("tasks", tasks)
    changed = False
    for t in tasks:
        v = st.checkbox(t["title"], value=t["done"], key=t["id"])
        if v != t["done"]:
            t["done"] = v
            changed = True
    if changed:
        write_list("tasks", tasks)

with tab2:
    expenses = read_list("expenses")
    with st.form("exp_form", clear_on_submit=True):
        note = st.text_input("Note")
        amt = st.text_input("Amount (INR)", placeholder="150.00")
        if st.form_submit_button("Save") and note.strip():
            try:
                val = Decimal(amt.strip())
                expenses.append({"id": str(uuid4()), "note": note.strip(), "amount": str(val)})
                write_list("expenses", expenses)
            except InvalidOperation:
                st.error("Enter a valid number.")
    total = sum((Decimal(e["amount"]) for e in expenses), Decimal("0.00"))
    st.metric("Total", f"₹{total}")
    for e in reversed(expenses[-15:]):
        st.write(f"- {e['note']}: ₹{e['amount']}")

with tab3:
    notes = read_list("journal")
    text = st.text_area("Private note")
    if st.button("Save Note") and text.strip():
        notes.append({"id": str(uuid4()), "text": text.strip(), "at": datetime.now(timezone.utc).isoformat()})
        write_list("journal", notes)
        st.success("Saved.")
    for n in reversed(notes[-10:]):
        st.write(f"- {n['text']}")