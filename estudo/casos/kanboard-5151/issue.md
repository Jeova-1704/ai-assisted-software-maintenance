moveTaskPosition does not move closed task

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development


### Actual behaviour


Calling `moveTaskPosition` on a closed task does not move the task but
returns `true`.

In particular, I make a call like this:

    C = kbrd.Client(..)

    result = C.execute(
        method='moveTaskPosition',
        kwargs={
            'task_id': 104,
            'project_id': 1,
            'column_id': 4,
            'position': 1,
            'swimlane_id': 341,
        },
    )

`result` will be `True`, but the task will remain in the same swimlane.

Note that the swimlane the task is currently in, and the target swimlane
are both actually disabled, but that does not seem to have effect:
re-enabling either or both swimlanes does not fix this, but opened task
can still be moved between disabled swimlanes.

(I could get into details of my use case for this; I will assume it's
not needed for now.)


### Expected behaviour

Preferably, the task should be moved no matter its status.

Alternatively, the API should raise the failure.


### Steps to reproduce

 1. Create at least 2 swimlanes
 2. Create a task in one of the swimlanes.
 3. Close the task
 4. Try to move it to another swimlane using API.


### Logs

The action does not produce anything in logs (watched `podman logs -f ..`).


### Configuration

- Kanboard version: docker.io/kanboard/kanboard:v1.2.26
- Database type and version: sqlite-??
- PHP version: 8.1.14
- OS: Debian 11
- Browser: ~
