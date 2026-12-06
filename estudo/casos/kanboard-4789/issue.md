Filtering by Category does not show results when the category name is a number

<!-- Please, read the documentation: https://docs.kanboard.org/ -->

### Actual behaviour

Created a category "123" and a task belonging to it. Turned on a filter to show "123" category only. No results shown.

### Expected behaviour

Should show the task created with a Category.

### Steps to reproduce

Possibly all categories which are a number, but not sure.
Might be a SQLite specific problem only?


### Configuration

- Kanboard version: 1.2.19
- Database type and version: SQlite 3
- PHP version: 7.3
- OS: Debian 10
- Browser: Safari, Firefox
