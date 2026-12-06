Automatic action "TaskMoveColumnClosed" does not log column movement

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

### Actual behaviour

The automatic action "Move task to another column when it is closed" (\Kanboard\Action\TaskMoveColumnClosed) works, but does not log column movements in the task activity view and task transitions view.

### Expected behaviour

Column movements get logged. Important for analysis.

### Steps to reproduce

1. Add automatic action "Move task to another column when it is closed" with any destination column
2. Create task in a column other than destination column
3. Close task (automatically moves to destination column then)
4.  Look at the task activities or transitions -> Column movement is not logged

### Configuration

- Kanboard version: 1.2.27
- Database type and version: MariaDB 10.3
- PHP version: 7.4
- OS: Linux
- Browser: All
