"""Task Manager CLI - Main entry point."""

import typer
from rich.console import Console
from rich.table import Table
from typing import Optional
from datetime import datetime
from storage import TaskStorage
from models import Priority

app = typer.Typer(help="Task Manager CLI - Manage your tasks efficiently")
console = Console()
storage = TaskStorage()


def parse_date(date_str: str) -> datetime:
    """Parse date string to datetime object.
    
    Supports:
    - YYYY-MM-DD
    - YYYY-MM-DD HH:MM
    """
    try:
        return datetime.fromisoformat(date_str)
    except ValueError:
        # Try appending default time if only date provided
        try:
            return datetime.fromisoformat(f"{date_str} 00:00:00")
        except ValueError:
            raise typer.BadParameter("Date must be in YYYY-MM-DD or YYYY-MM-DD HH:MM format")


@app.command()
def add(
    title: str = typer.Argument(..., help="Task title"),
    description: str = typer.Option("", "--description", "-d", help="Task description"),
    priority: Optional[Priority] = typer.Option(None, "--priority", "-p", help="Priority (high, medium, low)"),
    tags: Optional[str] = typer.Option(None, "--tags", "-t", help="Comma-separated tags"),
    due_date: Optional[str] = typer.Option(None, "--due-date", "--due", help="Due date (YYYY-MM-DD or YYYY-MM-DD HH:MM)"),
    recurrence: Optional[str] = typer.Option(None, "--recurrence", "-r", help="Recurrence (daily, weekly, monthly)")
) -> None:
    """Add a new task."""
    try:
        # Parse tags if provided
        tag_list = [tag.strip() for tag in tags.split(",")] if tags else []
        
        # Parse due date
        parsed_due_date = parse_date(due_date) if due_date else None
        
        # Validate recurrence
        if recurrence and recurrence not in ["daily", "weekly", "monthly"]:
            raise typer.BadParameter("Recurrence must be one of: daily, weekly, monthly")
        
        task = storage.add_task(
            title=title, 
            description=description,
            priority=priority,
            tags=tag_list,
            due_date=parsed_due_date,
            recurrence=recurrence
        )
        console.print(f"✅ Task added successfully! ID: {task.id}", style="bold green")
        console.print(f"   Title: {task.title}")
        if task.description:
            console.print(f"   Description: {task.description}")
        if task.priority:
            priority_colors = {"high": "red", "medium": "yellow", "low": "green"}
            console.print(f"   Priority: [{priority_colors[task.priority.value]}]{task.priority.value.upper()}[/{priority_colors[task.priority.value]}]")
        if task.tags:
            console.print(f"   Tags: {', '.join(task.tags)}")
        if task.due_date:
            console.print(f"   Due: {task.due_date.strftime('%Y-%m-%d %H:%M')}")
        if task.recurrence:
            console.print(f"   Recurrence: {task.recurrence}")
            
    except Exception as e:
        console.print(f"❌ Error adding task: {e}", style="bold red")
        raise typer.Exit(code=1)


@app.command()
def list(
    all: bool = typer.Option(False, "--all", "-a", help="Show completed tasks too"),
    filter_status: Optional[str] = typer.Option(None, "--filter-status", help="Filter by status (complete/incomplete)"),
    filter_priority: Optional[Priority] = typer.Option(None, "--filter-priority", help="Filter by priority (high/medium/low)"),
    filter_tag: Optional[str] = typer.Option(None, "--filter-tag", help="Filter by tag"),
    sort: Optional[str] = typer.Option(None, "--sort", help="Sort by (due-date/priority/title)")
) -> None:
    """List all tasks."""
    try:
        # Get tasks with filters
        if filter_status or filter_priority or filter_tag:
            tasks = storage.filter_tasks(
                status=filter_status,
                priority=filter_priority.value if filter_priority else None,
                tag=filter_tag
            )
        else:
            tasks = storage.get_all_tasks()
            # Filter tasks if not showing all
            if not all:
                tasks = [task for task in tasks if not task.completed]
        
        # Apply sorting if requested
        if sort:
            tasks = storage.sort_tasks(tasks, sort)
        
        if not tasks:
            console.print("📋 No tasks found. Add one with 'add' command!", style="yellow")
            return
        
        # Create table
        table = Table(title="📋 Your Tasks", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Status", width=8)
        table.add_column("Priority", width=10)
        table.add_column("Title", style="white")
        table.add_column("Due Date", style="yellow", width=16)
        table.add_column("Tags", style="blue", width=20)
        
        for task in tasks:
            status = "✓ Done" if task.completed else "○ Todo"
            status_style = "green" if task.completed else "yellow"
            
            # Format priority
            if task.priority:
                priority_colors = {"high": "red", "medium": "yellow", "low": "green"}
                priority_str = f"[{priority_colors[task.priority.value]}]{task.priority.value.upper()}[/{priority_colors[task.priority.value]}]"
            else:
                priority_str = "[dim]-[/dim]"
            
            # Format due date
            if task.due_date:
                due_str = task.due_date.strftime("%Y-%m-%d %H:%M")
                # Highlight overdue
                if not task.completed and task.due_date < datetime.now():
                    due_str = f"[red]{due_str}[/red]"
                
                if task.recurrence:
                    due_str += f" ⟳ {task.recurrence[0].upper()}"
            else:
                due_str = "[dim]-[/dim]"
            
            # Format tags
            tags_str = ", ".join(task.tags) if task.tags else "[dim]-[/dim]"
            
            table.add_row(
                str(task.id),
                f"[{status_style}]{status}[/{status_style}]",
                priority_str,
                task.title,
                due_str,
                tags_str
            )
        
        console.print(table)
        
        if not all and not filter_status:
            completed_count = len([t for t in storage.get_all_tasks() if t.completed])
            if completed_count > 0:
                console.print(f"\n💡 Tip: Use --all to see {completed_count} completed task(s)", style="dim")
                
    except Exception as e:
        console.print(f"❌ Error listing tasks: {e}", style="bold red")
        raise typer.Exit(code=1)


@app.command()
def update(
    task_id: int = typer.Argument(..., help="Task ID to update"),
    title: Optional[str] = typer.Option(None, "--title", "-t", help="New title"),
    description: Optional[str] = typer.Option(None, "--description", "-d", help="New description"),
    priority: Optional[Priority] = typer.Option(None, "--priority", "-p", help="New priority (high/medium/low)"),
    tags: Optional[str] = typer.Option(None, "--tags", help="New comma-separated tags"),
    due_date: Optional[str] = typer.Option(None, "--due-date", "--due", help="New due date"),
    recurrence: Optional[str] = typer.Option(None, "--recurrence", "-r", help="New recurrence")
) -> None:
    """Update a task's title or description."""
    try:
        # Check if task exists
        task = storage.get_task_by_id(task_id)
        if not task:
            console.print(f"❌ Task with ID {task_id} not found!", style="bold red")
            raise typer.Exit(code=1)
        
        # Prepare updates
        updates = {}
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if priority is not None:
            updates["priority"] = priority
        if tags is not None:
            updates["tags"] = [tag.strip() for tag in tags.split(",")]
        if due_date is not None:
            updates["due_date"] = parse_date(due_date)
        if recurrence is not None:
            if recurrence not in ["daily", "weekly", "monthly"]:
                raise typer.BadParameter("Recurrence must be one of: daily, weekly, monthly")
            updates["recurrence"] = recurrence
        
        if not updates:
            console.print("⚠️  No updates provided.", style="yellow")
            return
        
        # Update task
        updated_task = storage.update_task(task_id, **updates)
        console.print(f"✅ Task {task_id} updated successfully!", style="bold green")
        console.print(f"   Title: {updated_task.title}")
        if updated_task.description:
            console.print(f"   Description: {updated_task.description}")
        if updated_task.priority:
            priority_colors = {"high": "red", "medium": "yellow", "low": "green"}
            console.print(f"   Priority: [{priority_colors[updated_task.priority.value]}]{updated_task.priority.value.upper()}[/{priority_colors[updated_task.priority.value]}]")
        if updated_task.tags:
            console.print(f"   Tags: {', '.join(updated_task.tags)}")
        if updated_task.due_date:
            console.print(f"   Due: {updated_task.due_date.strftime('%Y-%m-%d %H:%M')}")
        if updated_task.recurrence:
            console.print(f"   Recurrence: {updated_task.recurrence}")
        
    except Exception as e:
        console.print(f"❌ Error updating task: {e}", style="bold red")
        raise typer.Exit(code=1)


@app.command()
def delete(
    task_id: int = typer.Argument(..., help="Task ID to delete"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation")
) -> None:
    """Delete a task."""
    try:
        # Check if task exists
        task = storage.get_task_by_id(task_id)
        if not task:
            console.print(f"❌ Task with ID {task_id} not found!", style="bold red")
            raise typer.Exit(code=1)
        
        # Confirm deletion
        if not force:
            confirm = typer.confirm(f"Are you sure you want to delete task {task_id}: '{task.title}'?")
            if not confirm:
                console.print("❌ Deletion cancelled.", style="yellow")
                return
        
        # Delete task
        storage.delete_task(task_id)
        console.print(f"✅ Task {task_id} deleted successfully!", style="bold green")
        
    except Exception as e:
        console.print(f"❌ Error deleting task: {e}", style="bold red")
        raise typer.Exit(code=1)


@app.command()
def complete(
    task_id: int = typer.Argument(..., help="Task ID to toggle completion")
) -> None:
    """Toggle a task's completion status."""
    try:
        # Check if task exists
        task = storage.get_task_by_id(task_id)
        if not task:
            console.print(f"❌ Task with ID {task_id} not found!", style="bold red")
            raise typer.Exit(code=1)
        
        # Toggle completion
        updated_task = storage.toggle_complete(task_id)
        
        if updated_task.completed:
            console.print(f"✅ Task {task_id} marked as complete! 🎉", style="bold green")
            if updated_task.recurrence:
                console.print(f"   🔄 Recurring task! Next instance created.", style="blue")
        else:
            console.print(f"🔄 Task {task_id} marked as incomplete.", style="bold yellow")
        
        console.print(f"   {updated_task.title}")
        
    except Exception as e:
        console.print(f"❌ Error toggling task: {e}", style="bold red")
        raise typer.Exit(code=1)


@app.command()
def search(
    keyword: str = typer.Argument(..., help="Keyword to search for")
) -> None:
    """Search tasks by keyword."""
    try:
        tasks = storage.search_tasks(keyword)
        
        if not tasks:
            console.print(f"🔍 No tasks found matching '{keyword}'", style="yellow")
            return
            
        # Create table
        table = Table(title=f"🔍 Search Results: '{keyword}'", show_header=True, header_style="bold magenta")
        table.add_column("ID", style="cyan", width=6)
        table.add_column("Status", width=8)
        table.add_column("Priority", width=10)
        table.add_column("Title", style="white")
        table.add_column("Due Date", style="yellow", width=16)
        table.add_column("Tags", style="blue", width=20)
        
        for task in tasks:
            status = "✓ Done" if task.completed else "○ Todo"
            status_style = "green" if task.completed else "yellow"
            
            # Format priority
            if task.priority:
                priority_colors = {"high": "red", "medium": "yellow", "low": "green"}
                priority_str = f"[{priority_colors[task.priority.value]}]{task.priority.value.upper()}[/{priority_colors[task.priority.value]}]"
            else:
                priority_str = "[dim]-[/dim]"
            
            # Format due date
            if task.due_date:
                due_str = task.due_date.strftime("%Y-%m-%d %H:%M")
                if task.recurrence:
                    due_str += f" ⟳ {task.recurrence[0].upper()}"
            else:
                due_str = "[dim]-[/dim]"
            
            # Format tags
            tags_str = ", ".join(task.tags) if task.tags else "[dim]-[/dim]"
            
            table.add_row(
                str(task.id),
                f"[{status_style}]{status}[/{status_style}]",
                priority_str,
                task.title,
                due_str,
                tags_str
            )
        
        console.print(table)
        
    except Exception as e:
        console.print(f"❌ Error searching tasks: {e}", style="bold red")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
