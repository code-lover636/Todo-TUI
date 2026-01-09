#!/usr/bin/env python3
"""
TUI Todo Application using curses and TinyDB
Format: <date> <time> <priority> <task>
Example: today 14:00 HIGH Complete project report
         tomorrow 09:00 MEDIUM Team meeting
         2025-11-15 16:00 LOW Review docs
"""

import curses
import sys
from datetime import datetime, timedelta
from tinydb import TinyDB, Query
from pathlib import Path


class TodoApp:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.db = TinyDB('todos.json')
        self.tasks_table = self.db.table('tasks')
        self.current_input = ""
        self.all_tasks_scroll = 0
        self.today_tasks_scroll = 0
        self.cursor_pos = 0
        self.status_message = "Press Ctrl+Q to quit, Ctrl+H for help"
        
        # Initialize colors
        curses.start_color()
        curses.init_pair(1, curses.COLOR_CYAN, curses.COLOR_BLACK)      # Border
        curses.init_pair(2, curses.COLOR_GREEN, curses.COLOR_BLACK)     # HIGH priority
        curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)    # MEDIUM priority
        curses.init_pair(4, curses.COLOR_WHITE, curses.COLOR_BLACK)     # LOW priority
        curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)       # Error
        curses.init_pair(6, curses.COLOR_MAGENTA, curses.COLOR_BLACK)   # Headers
        
        # Disable cursor
        curses.curs_set(1)
        
    def get_all_tasks(self):
        """Get all tasks from database"""
        tasks = self.tasks_table.all()
        # Sort by time
        return sorted(tasks, key=lambda x: x.get('time', '00:00'))
    
    def get_today_tasks(self):
        """Get tasks for today"""
        today = datetime.now().strftime('%Y-%m-%d')
        Task = Query()
        tasks = self.tasks_table.search(Task.date == today)
        # Sort by time
        return sorted(tasks, key=lambda x: x.get('time', '00:00'))
    
    def parse_date_keyword(self, date_str):
        """Parse date keywords like 'today', 'tomorrow', or date string"""
        date_str_lower = date_str.lower()
        
        if date_str_lower == 'today':
            return datetime.now().strftime('%Y-%m-%d')
        elif date_str_lower == 'tomorrow':
            return (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        else:
            # Try to parse as date
            try:
                parsed_date = datetime.strptime(date_str, '%Y-%m-%d')
                return parsed_date.strftime('%Y-%m-%d')
            except ValueError:
                raise ValueError("Invalid date. Use 'today', 'tomorrow', or YYYY-MM-DD format")
    
    def parse_task_input(self, input_str):
        """Parse task input in format: <date> <time> <priority> <task>"""
        parts = input_str.strip().split(' ', 3)
        
        if len(parts) < 4:
            raise ValueError("Format: <date> <time> <priority> <task>. Example: today 14:00 HIGH Complete report")
        
        date_str, time_str, priority, task = parts
        
        # Parse date
        task_date = self.parse_date_keyword(date_str)
        
        # Validate time format
        try:
            datetime.strptime(time_str, '%H:%M')
        except ValueError:
            raise ValueError("Invalid time format. Use HH:MM (e.g., 14:00)")
        
        # Validate priority
        priority = priority.upper()
        if priority not in ['HIGH', 'MEDIUM', 'LOW']:
            raise ValueError("Priority must be HIGH, MEDIUM, or LOW")
        
        return {
            'time': time_str,
            'priority': priority,
            'task': task,
            'date': task_date,
            'created_at': datetime.now().isoformat()
        }
    
    def add_task(self, task_data):
        """Add a new task to the database"""
        self.tasks_table.insert(task_data)
    
    def delete_task(self, doc_id):
        """Delete a task by ID"""
        self.tasks_table.remove(doc_ids=[doc_id])
    
    def draw_border(self, win, title=""):
        """Draw a border around a window with optional title"""
        win.box()
        if title:
            win.addstr(0, 2, f" {title} ", curses.color_pair(6) | curses.A_BOLD)
    
    def draw_all_tasks_panel(self, win, height, width):
        """Draw the left panel showing all tasks"""
        win.clear()
        self.draw_border(win, "All Tasks")
        
        tasks = self.get_all_tasks()
        max_display = height - 4  # Account for border and padding
        
        # Group tasks by date
        current_date = None
        display_idx = 0
        
        for task in tasks[self.all_tasks_scroll:]:
            if display_idx >= max_display:
                break
            
            # Show date header if date changed
            if task['date'] != current_date:
                current_date = task['date']
                # Parse and format date nicely
                task_date = datetime.strptime(task['date'], '%Y-%m-%d')
                today = datetime.now().date()
                tomorrow = today + timedelta(days=1)
                
                if task_date.date() == today:
                    date_label = f"--- Today ({task['date']}) ---"
                elif task_date.date() == tomorrow:
                    date_label = f"--- Tomorrow ({task['date']}) ---"
                else:
                    date_label = f"--- {task['date']} ---"
                
                try:
                    win.addstr(display_idx + 2, 2, date_label, curses.color_pair(6) | curses.A_BOLD)
                except curses.error:
                    pass
                display_idx += 1
                
                if display_idx >= max_display:
                    break
            
            # Choose color based on priority
            if task['priority'] == 'HIGH':
                color = curses.color_pair(2)
            elif task['priority'] == 'MEDIUM':
                color = curses.color_pair(3)
            else:
                color = curses.color_pair(4)
            
            # Format task line
            task_line = f"  {task['time']} [{task['priority']:6}] {task['task']}"
            
            # Truncate if too long
            max_width = width - 4
            if len(task_line) > max_width:
                task_line = task_line[:max_width-3] + "..."
            
            try:
                win.addstr(display_idx + 2, 2, task_line, color)
            except curses.error:
                pass
            
            display_idx += 1
        
        # Show scroll indicator
        if len(tasks) > max_display:
            scroll_info = f"[{self.all_tasks_scroll + 1}-{min(self.all_tasks_scroll + max_display, len(tasks))}/{len(tasks)}]"
            try:
                win.addstr(height - 1, width - len(scroll_info) - 2, scroll_info, curses.color_pair(1))
            except curses.error:
                pass
        
        win.refresh()
    
    def draw_today_tasks_panel(self, win, height, width):
        """Draw the right panel showing today's tasks"""
        win.clear()
        self.draw_border(win, f"Today's Tasks ({datetime.now().strftime('%Y-%m-%d')})")
        
        tasks = self.get_today_tasks()
        max_display = height - 2  # Account for border
        
        if not tasks:
            try:
                win.addstr(2, 2, "No tasks for today", curses.color_pair(4))
            except curses.error:
                pass
        else:
            # Display tasks
            for idx, task in enumerate(tasks[self.today_tasks_scroll:self.today_tasks_scroll + max_display]):
                if idx >= max_display:
                    break
                
                # Choose color based on priority
                if task['priority'] == 'HIGH':
                    color = curses.color_pair(2)
                elif task['priority'] == 'MEDIUM':
                    color = curses.color_pair(3)
                else:
                    color = curses.color_pair(4)
                
                # Format task line
                task_line = f"{task['time']} [{task['priority']:6}] {task['task']}"
                
                # Truncate if too long
                max_width = width - 4
                if len(task_line) > max_width:
                    task_line = task_line[:max_width-3] + "..."
                
                try:
                    win.addstr(idx + 2, 2, task_line, color)
                except curses.error:
                    pass
            
            # Show scroll indicator
            if len(tasks) > max_display:
                scroll_info = f"[{self.today_tasks_scroll + 1}-{min(self.today_tasks_scroll + max_display, len(tasks))}/{len(tasks)}]"
                try:
                    win.addstr(height - 1, width - len(scroll_info) - 2, scroll_info, curses.color_pair(1))
                except curses.error:
                    pass
        
        win.refresh()
    
    def draw_input_box(self, win, height, width):
        """Draw the input box for adding tasks"""
        win.clear()
        self.draw_border(win, "Add Task")
        
        # Show format hint
        hint = "Format: DATE TIME PRIORITY TASK (e.g., today 14:00 HIGH Report)"
        try:
            win.addstr(1, 2, hint, curses.color_pair(4))
        except curses.error:
            pass
        
        # Show current input
        prompt = "> "
        try:
            win.addstr(2, 2, prompt)
            # Display input with cursor
            max_input_width = width - len(prompt) - 4
            display_input = self.current_input
            if len(display_input) > max_input_width:
                display_input = display_input[-(max_input_width):]
            win.addstr(2, 2 + len(prompt), display_input)
        except curses.error:
            pass
        
        win.refresh()
    
    def draw_status_bar(self, win, width):
        """Draw the status bar at the bottom"""
        win.clear()
        try:
            win.addstr(0, 0, self.status_message[:width-1], curses.color_pair(1))
        except curses.error:
            pass
        win.refresh()
    
    def show_help(self):
        """Show help dialog"""
        help_text = [
            "TODO APP - HELP",
            "",
            "COMMANDS:",
            "  Ctrl+Q  - Quit application",
            "  Ctrl+H  - Show this help",
            "  Ctrl+D  - Delete oldest task",
            "  Ctrl+C  - Clear all tasks",
            "  UP/DOWN - Scroll all tasks",
            "  LEFT/RIGHT - Scroll today's tasks",
            "",
            "ADDING TASKS:",
            "  Format: DATE TIME PRIORITY TASK",
            "  Date: today, tomorrow, or YYYY-MM-DD",
            "  Examples:",
            "    today 14:00 HIGH Complete project",
            "    tomorrow 09:00 MEDIUM Team meeting",
            "    2025-11-15 16:00 LOW Review docs",
            "  Priority: HIGH, MEDIUM, or LOW",
            "",
            "Press any key to continue..."
        ]
        
        # Create a centered window
        max_h, max_w = self.stdscr.getmaxyx()
        help_h = len(help_text) + 4
        help_w = 60
        start_y = (max_h - help_h) // 2
        start_x = (max_w - help_w) // 2
        
        help_win = curses.newwin(help_h, help_w, start_y, start_x)
        help_win.box()
        help_win.addstr(0, 2, " HELP ", curses.color_pair(6) | curses.A_BOLD)
        
        for idx, line in enumerate(help_text):
            try:
                if line.startswith("TODO APP"):
                    help_win.addstr(idx + 2, 2, line, curses.color_pair(6) | curses.A_BOLD)
                elif line.isupper() and line.endswith(":"):
                    help_win.addstr(idx + 2, 2, line, curses.color_pair(2) | curses.A_BOLD)
                else:
                    help_win.addstr(idx + 2, 2, line)
            except curses.error:
                pass
        
        help_win.refresh()
        help_win.getch()
    
    def run(self):
        """Main application loop"""
        while True:
            # Get terminal size
            max_h, max_w = self.stdscr.getmaxyx()
            
            # Calculate panel dimensions
            half_w = max_w // 2
            input_h = 5
            status_h = 1
            tasks_h = max_h - input_h - status_h
            
            # Create windows
            all_tasks_win = curses.newwin(tasks_h, half_w, 0, 0)
            today_tasks_win = curses.newwin(max_h - status_h, half_w, 0, half_w)
            input_win = curses.newwin(input_h, half_w, tasks_h, 0)
            status_win = curses.newwin(status_h, max_w, max_h - status_h, 0)
            
            # Draw all panels
            self.draw_all_tasks_panel(all_tasks_win, tasks_h, half_w)
            self.draw_today_tasks_panel(today_tasks_win, max_h - status_h, half_w)
            self.draw_input_box(input_win, input_h, half_w)
            self.draw_status_bar(status_win, max_w)
            
            # Get user input
            input_win.move(2, 2 + len("> ") + len(self.current_input))
            key = self.stdscr.getch()
            
            # Handle input (Ctrl+key combinations)
            if key == 17:  # Ctrl+Q
                break
            elif key == 8:  # Ctrl+H
                self.show_help()
            elif key == 4:  # Ctrl+D
                # Delete oldest task
                tasks = self.get_all_tasks()
                if tasks:
                    self.tasks_table.remove(doc_ids=[tasks[0].doc_id])
                    self.status_message = "Task deleted"
                else:
                    self.status_message = "No tasks to delete"
            elif key == 3:  # Ctrl+C
                # Clear all tasks
                self.tasks_table.truncate()
                self.status_message = "All tasks cleared"
                self.all_tasks_scroll = 0
                self.today_tasks_scroll = 0
            elif key == curses.KEY_UP:
                # Scroll all tasks up
                if self.all_tasks_scroll > 0:
                    self.all_tasks_scroll -= 1
            elif key == curses.KEY_DOWN:
                # Scroll all tasks down
                tasks = self.get_all_tasks()
                if self.all_tasks_scroll < len(tasks) - 1:
                    self.all_tasks_scroll += 1
            elif key == curses.KEY_LEFT:
                # Scroll today's tasks up
                if self.today_tasks_scroll > 0:
                    self.today_tasks_scroll -= 1
            elif key == curses.KEY_RIGHT:
                # Scroll today's tasks down
                tasks = self.get_today_tasks()
                if self.today_tasks_scroll < len(tasks) - 1:
                    self.today_tasks_scroll += 1
            elif key == ord('\n') or key == 10:
                # Enter key - add task
                if self.current_input.strip():
                    try:
                        task_data = self.parse_task_input(self.current_input)
                        self.add_task(task_data)
                        self.status_message = f"Task added: {task_data['task']}"
                        self.current_input = ""
                    except ValueError as e:
                        self.status_message = f"Error: {str(e)}"
                        curses.beep()
            elif key == curses.KEY_BACKSPACE or key == 127:
                # Backspace
                if self.current_input:
                    self.current_input = self.current_input[:-1]
            elif 32 <= key <= 126:
                # Printable characters
                self.current_input += chr(key)
            
            # Clear the screen
            self.stdscr.clear()
            self.stdscr.refresh()


def main(stdscr):
    """Main entry point"""
    app = TodoApp(stdscr)
    app.run()


if __name__ == "__main__":
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nGoodbye!")
        sys.exit(0)
