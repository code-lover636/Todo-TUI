# TUI Todo Application

A terminal-based todo application built with Python's curses library and TinyDB for data storage.

## Features

- **Dual Panel Layout**: 
  - Left panel: Shows all tasks
  - Right panel: Shows today's tasks
- **Priority System**: HIGH, MEDIUM, LOW with color coding
- **Time-based Tasks**: Schedule tasks with specific times
- **Persistent Storage**: Tasks saved in `todos.json` using TinyDB
- **Keyboard Controls**: Full keyboard navigation

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python todo_app.py
```

### Adding Tasks

Use the input box at the bottom left with the format:
```
HH:MM PRIORITY TASK
```

Examples:
- `09:00 HIGH Team meeting`
- `14:30 MEDIUM Review pull requests`
- `18:00 LOW Grocery shopping`

### Keyboard Controls

- `q` - Quit application
- `h` - Show help dialog
- `d` - Delete oldest task
- `c` - Clear all tasks
- `UP/DOWN` - Scroll through all tasks (left panel)
- `LEFT/RIGHT` - Scroll through today's tasks (right panel)
- `ENTER` - Submit new task
- `BACKSPACE` - Delete character in input

### Priority Colors

- **HIGH** - Green
- **MEDIUM** - Yellow
- **LOW** - White

## Data Storage

Tasks are stored in `todos.json` in the same directory as the application. Each task contains:
- Time (HH:MM format)
- Priority (HIGH/MEDIUM/LOW)
- Task description
- Date (YYYY-MM-DD)
- Creation timestamp

## Requirements

- Python 3.6+
- TinyDB 4.8.0+
- Unix-like system (Linux, macOS) or Windows with curses support
