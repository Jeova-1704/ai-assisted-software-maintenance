Wildcard-Search not working properly

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

### Actual behaviour

Search for "tag:UC*" does not find tasks with tag "UC: ExampleUseCase".

### Expected behaviour

Search for "tag:UC*" finds tasks with tag "UC: ExampleUseCase".

To my understanding, wildcards should work like this, [according to documentation](https://docs.kanboard.org/en/latest/user_guide/search.html#search-by-external-reference). Please consider this a feature request if I got anything wrong and wildcard-search is not supposed to work that way.

### Steps to reproduce

1. Create a task with tag "UC: ExampleUseCase"
2. Search for "tag:UC*" and note that the search returns no results.

### Configuration

- Kanboard version: Kanboard v1.2.21 (running in Docker)
- Database type and version: sqlite 3.36.0
- PHP version: PHP 7.4.27
- OS: MacOS Monterey 12.2 (Client), Ubuntu Server 20.04.3 LTS / Docker (Server)
- Browser: Safari 15.3 (17612.4.9.1.5) AND Firefox 96.0.3 (64-bit)
