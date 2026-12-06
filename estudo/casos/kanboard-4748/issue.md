Recurring task: All external links are automatically removed, when a new recurring task is generated

### Actual behaviour
All external links of a task are automatically removed, when a new recurring task is generated.

### Expected behaviour
The new generated recurring task should contain all external links of its ancestor task.

### Steps to reproduce

1. Create a new task in any column of a swimlane.
2. Set `Due Date` to any future date.
3. Open the new task and click on `Edit recurrence`
4. Edit recurrence
    1. Set `Generate recurrent task` to `Yes`
    2. Set `Trigger to generate recurrent task` to `When task is closed`
    3. Set `Factor to calculate new due date` to `1`
    4. Set `Timeframe to calculate new due date` to `Day(s)`
    5. Set `Base date to calculate new due date` to `Existing due date`
    6. Click on `Save`
5. Click on `Add external link`
    1. Set `External link` to any valid external link. For example: `https://wiki.gentoo.org/`
    2. Set `Link type` to `Auto`
    3. Click on `Save`
    4. Set `Dependency` to `Related`
    5. Click on `Save`
6. Either `move` the task to a column, which closes the task automatically or click on `Close this task`
7. Click on `Board` or type `vb` on the keyboard
8. Search for the new generated task and open it
9. Take a look at `External links`, which should be empty.

### Current workaround

Mention links in the task description as `Markdown`, to persist them in recurring tasks: `[<some_description>](<some_external_link)`

### Screenshots

None.

### Logs

None.

### Configuration

- Kanboard version: `1.2.18`
- Database type and version: `sqlite 3.27.2`
- PHP version: `7.3.27-1~deb10u1` (Using `NGINX Unit`: `unit` and `unit-php` version `1.22.0-1~buster`)
- OS: `Debian 10 (Buster)`
- Browser: `ungoogled-chromium` version `88.0.4324.182`

---

Other meta information of a task might be affected as well.

Might be related to: #4253
