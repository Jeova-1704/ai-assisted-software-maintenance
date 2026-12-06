Getting "Invalid date" when running on PHP version 8.2

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

### Actual behaviour

Application settings are configured as follows:
- *Date format:* `Y/m/d`
- *Time format:* `H:i`

When trying to save the date of `2022/12/26 18:42` (the time as of now), the UI shows "Invalid Date" below either the due date field, or the start date field. This persists if changing either field to `2022-12-26 18:42` (which, appears to be acceptable per the documentation and code).

### Expected behaviour

The date is accepted without issue.

### Steps to reproduce

See above. Changing the webserver to use PHP 8.1 does not have this issue at all (with no other changes), hence I suspect the issue has something to do with how PHP 8.2 is interacting with dates (and/or, related to some date lib this app is using). In PHP docs, I see there is some backwards incompatible changes related to dates ([ref - "Migrating from PHP 8.1.x to 8.2.x"](https://www.php.net/manual/en/migration82.incompatible.php#migration82.incompatible.date)), but not sure if this is exactly why.

### Configuration

- **Kanboard version:** `1.2.25`
- **PHP version:** `8.2`
