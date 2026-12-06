[Bug] New Articles in Frontend not displayed

### Describe the bug

The feeds are constantly updated, even a manual update works well.

```
# sudo -u www-data /bin/php ./cli/actualize-user.php --user dirk
FreshRSS actualizing user “dirk”…
FreshRSS actualized 280 feeds for dirk (17 new articles)
```

But the new articles are not displayed.

### To Reproduce

1. Go to Website
2. New articles are not shown.

### Expected behavior

New articles should be displayed as unread.

### FreshRSS version

1.27.2-dev (recently updated)

### System information

- Database version: MariaDB 10.11.13
- PHP version: PHP 8.3.14
- Installation type: Git
- Web server type: Apache
- Device: Computer
- OS: Bluefin (based on Fedora 143), Windows, Tuxedo OS
- Browser: Firefox 145, Brave, Edge

### Additional context

_No response_
