[BUG] Images in enclosure in the Fever API

**Describe the bug**
The `html` field of articles in the Fever API had image enclosure attached to the article content, for feeds that had images as enclosures, but not in the content.

This is no longer the case for articles fetched after upgrading to 1.21.0, when syncing with the Fever API, but still works when syncing with the Google Reader API.

**To Reproduce**
- Refresh the feed on 1.21.0
- Sync with Fever API

**Expected behavior**
The article content should be the same in the FreshRSS and Google Reader APIs.

**Environment information (please complete the following information):**
- Example feed: https://www.digi24.ro/rss
- FreshRSS version: 1.21.0

**Additional context**
Fiery Feeds dev here - I'm going to switch to the Google Reader API soonish, if that is relevant for prioritisation :)
