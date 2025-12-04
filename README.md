# Task Manager CLI

A powerful, feature-rich command-line task manager built with Python and Typer.

## Setup

1. **Prerequisites**: Ensure you have [uv](https://github.com/astral-sh/uv) installed.
2. **Navigate to the project directory**:
   ```bash
   cd todos
   ```
3. **Install dependencies**:
   ```bash
   uv sync
   ```

## Usage

Run all commands using `uv run python main.py [COMMAND] [OPTIONS]`.

### 📝 Basic Task Management

**Add a task**
```bash
# Simple add
uv run python main.py add "Buy groceries"

# Add with description
uv run python main.py add "Write Report" --description "Q4 Financial Analysis"
```

**List tasks**
```bash
# List active tasks
uv run python main.py list

# List all tasks (including completed)
uv run python main.py list --all
```

**Complete a task**
```bash
uv run python main.py complete <TASK_ID>
# Example: uv run python main.py complete 1
```

**Update a task**
```bash
uv run python main.py update <TASK_ID> --title "New Title"
uv run python main.py update <TASK_ID> --description "New Description"
```

**Delete a task**
```bash
uv run python main.py delete <TASK_ID>
```

### 🚀 Organization Features

**Priority & Tags**
Add context to your tasks with priority levels (`high`, `medium`, `low`) and tags.
```bash
uv run python main.py add "Fix Prod Bug" --priority high --tags "work,urgent"
uv run python main.py update 1 --priority medium --tags "review,pending"
```

**Due Dates & Recurrence**
Set deadlines and create recurring tasks.
```bash
# Add task with due date (YYYY-MM-DD or YYYY-MM-DD HH:MM)
uv run python main.py add "Submit Report" --due-date "2025-12-31 17:00"

# Add recurring task (daily, weekly, monthly)
uv run python main.py add "Daily Standup" --recurrence daily

# Combine everything
uv run python main.py add "Weekly Review" --priority high --recurrence weekly --due-date "2025-12-05 09:00"
```

**Search**
Find tasks by keyword in title or description.
```bash
uv run python main.py search "bug"
```

**Filtering**
Filter the list view to find exactly what you need.
```bash
# Filter by priority
uv run python main.py list --filter-priority high

# Filter by tag
uv run python main.py list --filter-tag work

# Filter by status
uv run python main.py list --filter-status complete
```

**Sorting**
Sort your task list.
```bash
# Sort by priority (High -> Low)
uv run python main.py list --sort priority

# Sort alphabetically
uv run python main.py list --sort title

# Sort by due date (if set)
uv run python main.py list --sort due-date
```

## 🧪 Testing

Run the automated test suite to ensure everything is working correctly.
```bash
uv run pytest
```
