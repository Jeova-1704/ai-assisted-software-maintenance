[BUG] Setting the filter action breaks the feed source settings

**Describe the bug**
Setting a filter to mark as read unnecessary articles will break the feed source settings.

**To Reproduce**
Steps to reproduce the behavior:
1. Add feed https://www.hoxsin.co.jp/news/:
    - feed source type: HTML + XPATH
    - item: `//ul[@class="article-list"]/li`
    - item title: `descendant::a`
    - item contents: `.`
    - item link: `descendant::a/@href`
    - item datetime: `descendant::time`
    - custom date/time format: `Y/m/d`
    - item unique id: `descendant::a/@href`
2. At this point, the feed can be fetched right.
3. Set and save filter action:
    - `intitle:'委託者証拠金'`
4. At this point, the feed can no longer be fetched and the feed source settings are broken.

**Expected behavior**
Feed settings are remained, unnecessary articles are filtered and marked as read, and unfiltered articles can be fetched in an unread state.

**Screenshots**

**Environment information (please complete the following information):**
- OS: Windows 10 Version 22H2 (Build 19045.4046)
- Browser: Vivaldi 6.5.3206.63
- Server OS: Ubuntu 22.04
- FreshRSS version: 1.23.1
- Database version: SQLite
- PHP version: PHP 8.2.7
- Installation type: Docker

**Additional context**
