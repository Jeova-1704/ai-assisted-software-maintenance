[BUG] Long Feed URLs get truncated 

**Describe the bug**
I am using RSSBridge to generate some feeds. RSSBridge can produce lengthy URLs. I create one feed url composed of 482 characters but when used in FreshRSS it gets truncated to 475 characters. I noticed the mysql database field allows 511 as length. Somewhere else in the code, the feed url is being truncated. I have manually pasted the url in mysql and the feed works.

**To Reproduce**
Steps to reproduce the behavior:
1. Produce a url with more than 475 characters
2. create a new feed
3. After creation, check feed url to see that it gets truncated.

**Expected behavior**
Feed URL will get truncated to 475 characters


**Environment information (please complete the following information):**
- Device: x86 pc
- OS: Ubuntu 20.04
- Browser: Firefox
- FreshRSS version: 1.19.2
- Database version: 10.3.34-MariaDB
- PHP version: 7.4

**Suggestion**
Solve truncation problem and possibly increase length of Feed URL for compatibility with the useful RSSBridge
