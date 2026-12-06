Tasks do not update time spent-extimated when removing subtasks

This issue is:
Bug report


### Actual behaviour
When I remove a subtask, the parent task does not update time spent and estimated

### Expected behaviour
Parent task should update time spent and estimated

### Steps to reproduce
Create a task, and 2 subtask for it, with time spent and estimated.  
Remove one subtask.

### Configuration

- Kanboard version: 1.1.1
- Database type and version: mysql 5.5.59-0ubuntu0.14.04.1
- PHP version: 5.5.9-1ubuntu4.24
- OS: ubuntu 14.04
- Browser: Chromium 65.0.3325.181

### Proposed solution
In `SubtaskModel->remove` function we can detect main task id and call `$this->subtaskTimeTrackingModel->updateTaskTimeTracking($task['id'])` as in`SubtaskModel->update` function.
