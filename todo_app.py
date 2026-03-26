#!/usr/bin/env python3
"""Streamlit UI for Todo List Manager."""

import streamlit as st
import json
import os
from datetime import datetime, date

TODO_FILE = "todos.json"

# Page config
st.set_page_config(
    page_title="Todo List Manager",
    page_icon="✓",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .high-priority { background-color: #ffebee !important; }
    .medium-priority { background-color: #fff8e1 !important; }
    .low-priority { background-color: #e8f5e9 !important; }
    .overdue { color: #d32f2f !important; font-weight: bold; }
    .completed { text-decoration: line-through; color: #757575; }
    .todo-card {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 0.5rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.1);
    }
</style>
""", unsafe_allow_html=True)


def load_todos():
    """Load todos from file."""
    if os.path.exists(TODO_FILE):
        with open(TODO_FILE, 'r') as f:
            return json.load(f)
    return []


def save_todos(todos):
    """Save todos to file."""
    with open(TODO_FILE, 'w') as f:
        json.dump(todos, f, indent=2)


def get_priority_color(priority):
    """Get color based on priority."""
    colors = {
        "high": "#ff4b4b",
        "medium": "#ffa726",
        "low": "#4caf50"
    }
    return colors.get(priority, "#9e9e9e")


def is_overdue(todo):
    """Check if todo is overdue."""
    if todo["completed"] or not todo.get("deadline"):
        return False
    try:
        deadline_date = datetime.strptime(todo["deadline"], "%Y-%m-%d").date()
        return deadline_date < date.today()
    except:
        return False


def get_stats(todos):
    """Calculate statistics."""
    total = len(todos)
    completed = sum(1 for t in todos if t["completed"])
    pending = total - completed
    overdue = sum(1 for t in todos if is_overdue(t))
    high_priority = sum(1 for t in todos if not t["completed"] and t.get("priority") == "high")
    return {
        "total": total,
        "completed": completed,
        "pending": pending,
        "overdue": overdue,
        "high_priority": high_priority
    }


# Main app
def main():
    st.title("Todo List Manager")
    st.markdown("Track your tasks with priorities and deadlines")

    # Load todos
    todos = load_todos()

    # Sidebar for adding new todos
    with st.sidebar:
        st.header("Add New Task")

        new_task = st.text_input("Task description", placeholder="Enter your task...")

        col1, col2 = st.columns(2)
        with col1:
            priority = st.selectbox("Priority", ["low", "medium", "high"], index=1)
        with col2:
            deadline = st.date_input("Deadline", min_value=date.today())

        if st.button("Add Task", type="primary", use_container_width=True):
            if new_task.strip():
                todo = {
                    "id": max([t["id"] for t in todos], default=0) + 1,
                    "task": new_task.strip(),
                    "priority": priority,
                    "deadline": deadline.strftime("%Y-%m-%d"),
                    "completed": False,
                    "created": datetime.now().strftime("%Y-%m-%d %H:%M")
                }
                todos.append(todo)
                save_todos(todos)
                st.success("Task added successfully!")
                st.rerun()
            else:
                st.error("Please enter a task description")

        st.divider()

        # Statistics
        stats = get_stats(todos)
        st.header("Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total", stats["total"])
            st.metric("Completed", stats["completed"])
        with col2:
            st.metric("Pending", stats["pending"])
            st.metric("Overdue", stats["overdue"])

        if stats["high_priority"] > 0:
            st.warning(f"{stats['high_priority']} high priority task(s) pending!")

        st.divider()

        # Clear completed
        if st.button("Clear Completed", use_container_width=True):
            todos = [t for t in todos if not t["completed"]]
            for i, t in enumerate(todos, 1):
                t["id"] = i
            save_todos(todos)
            st.rerun()

    # Main content - Filter and Sort
    col1, col2, col3 = st.columns([2, 2, 1])

    with col1:
        filter_status = st.selectbox("Filter", ["All", "Pending", "Completed", "Overdue"])

    with col2:
        sort_by = st.selectbox("Sort by", ["Priority", "Deadline", "Created"])

    with col3:
        filter_priority = st.selectbox("Priority", ["All", "High", "Medium", "Low"])

    # Filter todos
    filtered_todos = todos.copy()

    if filter_status == "Pending":
        filtered_todos = [t for t in filtered_todos if not t["completed"]]
    elif filter_status == "Completed":
        filtered_todos = [t for t in filtered_todos if t["completed"]]
    elif filter_status == "Overdue":
        filtered_todos = [t for t in filtered_todos if is_overdue(t)]

    if filter_priority != "All":
        filtered_todos = [t for t in filtered_todos if t.get("priority", "medium").lower() == filter_priority.lower()]

    # Sort todos
    priority_order = {"high": 0, "medium": 1, "low": 2}
    if sort_by == "Priority":
        filtered_todos.sort(key=lambda x: priority_order.get(x.get("priority", "medium"), 1))
    elif sort_by == "Deadline":
        filtered_todos.sort(key=lambda x: x.get("deadline") or "9999-99-99")
    else:
        filtered_todos.sort(key=lambda x: x.get("created", ""), reverse=True)

    # Display todos
    st.divider()

    if not filtered_todos:
        st.info("No tasks to display. Add a new task from the sidebar!")
    else:
        for todo in filtered_todos:
            # Create a container for each todo
            priority_val = todo.get("priority", "medium")
            border_color = get_priority_color(priority_val)

            with st.container():
                col1, col2, col3, col4 = st.columns([0.5, 4, 1.5, 1.5])

                with col1:
                    # Checkbox for completion
                    completed = st.checkbox(
                        "",
                        value=todo["completed"],
                        key=f"check_{todo['id']}"
                    )
                    if completed != todo["completed"]:
                        todo["completed"] = completed
                        save_todos(todos)
                        st.rerun()

                with col2:
                    # Task description
                    task_text = todo["task"]
                    if todo["completed"]:
                        task_text = f"~~{task_text}~~"
                    st.markdown(f"**{task_text}**")

                    # Show created date
                    st.caption(f"Created: {todo.get('created', 'N/A')}")

                with col3:
                    # Priority badge
                    priority_label = priority_val.upper()
                    st.markdown(
                        f"<span style='color:{border_color}; font-weight:bold;'>{priority_label}</span>",
                        unsafe_allow_html=True
                    )

                    # Deadline
                    deadline_str = todo.get("deadline", "-")
                    if is_overdue(todo):
                        st.markdown(f"<span class='overdue'>OVERDUE: {deadline_str}</span>", unsafe_allow_html=True)
                    elif deadline_str and deadline_str != "-":
                        st.caption(f"Due: {deadline_str}")

                with col4:
                    # Edit and Delete buttons
                    col_a, col_b = st.columns(2)
                    with col_a:
                        if st.button("Edit", key=f"edit_{todo['id']}"):
                            st.session_state["editing"] = todo["id"]
                            st.rerun()
                    with col_b:
                        if st.button("Delete", key=f"delete_{todo['id']}"):
                            todos = [t for t in todos if t["id"] != todo["id"]]
                            for i, t in enumerate(todos, 1):
                                t["id"] = i
                            save_todos(todos)
                            st.rerun()

                st.divider()

    # Edit modal
    if "editing" in st.session_state:
        editing_id = st.session_state["editing"]
        todo_to_edit = next((t for t in todos if t["id"] == editing_id), None)

        if todo_to_edit:
            st.toast("Edit mode active", icon="✏️")

            new_task = st.text_input("Edit task", value=todo_to_edit["task"], key=f"edit_task_{editing_id}")
            col1, col2 = st.columns(2)
            with col1:
                new_priority = st.selectbox(
                    "Priority",
                    ["low", "medium", "high"],
                    index=["low", "medium", "high"].index(todo_to_edit.get("priority", "medium")),
                    key=f"edit_priority_{editing_id}"
                )
            with col2:
                current_deadline = todo_to_edit.get("deadline")
                default_date = datetime.strptime(current_deadline, "%Y-%m-%d").date() if current_deadline else date.today()
                new_deadline = st.date_input("Deadline", value=default_date, key=f"edit_deadline_{editing_id}")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("Save", type="primary", key=f"save_edit_{editing_id}"):
                    todo_to_edit["task"] = new_task
                    todo_to_edit["priority"] = new_priority
                    todo_to_edit["deadline"] = new_deadline.strftime("%Y-%m-%d")
                    save_todos(todos)
                    del st.session_state["editing"]
                    st.rerun()
            with col2:
                if st.button("Cancel", key=f"cancel_edit_{editing_id}"):
                    del st.session_state["editing"]
                    st.rerun()


if __name__ == "__main__":
    main()