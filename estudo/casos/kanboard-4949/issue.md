Case-Sensitivity in Search for Special Characters (ä, ü, ö, etc.)

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

<!-- Please, read the documentation: https://docs.kanboard.org/ -->

### Actual behaviour

Search is case insensitive, **except** for ä,ü,ö,...

### Expected behaviour

Search is case insensitive for **all** characters

### Steps to reproduce

1. Create new Task with Title "Änderung Config"
2. Search for "config" and "Config". Note: Your task is found with both search strings. Hence search is not case sensitive.
3. Search for "Änderung" and "änderung". Note: Your task is _only_ found with the first search string. Hence special Characters break case-insensitivity

### Configuration

- Kanboard version: Kanboard v1.2.21 (running in Docker)
- Database type and version: sqlite 3.36.0
- PHP version: PHP 7.4.27
- OS: MacOS Monterey 12.2 (Client), Ubuntu Server 20.04.3 LTS / Docker (Server)
- Browser: Safari 15.3 (17612.4.9.1.5) AND Firefox 96.0.3 (64-bit)
