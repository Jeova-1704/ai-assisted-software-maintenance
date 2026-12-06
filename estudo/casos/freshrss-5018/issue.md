[BUG] Lemmy share produce an incorrect url

**Describe the bug**
When I share to a Lemmy instance, the "name" attribute should be called "title" to populate the title of the post

**To Reproduce**
Steps to reproduce the behavior:
1. Go to Main app
2. Click on an article
3. Scroll down to end of article
4. Click on share
5. Select the lemmy instance
6. See the new post with Title empty because "title" attribute is not set

**Expected behavior**
The product link should not be this one
- https://lemmy.ml/create_post?url=[URL]&name=[TITLE]
but this one
- https://lemmy.ml/create_post?url=[URL]&title=[TITLE]

**Screenshots**
![Immagine.png](https://i.ibb.co/5xJYQgf/Immagine.png)
![Immagine.png](https://i.ibb.co/hKbK2Jd/Immagine.png)

**Environment information (please complete the following information):**
- Device: Web
- OS: Windows 10/Manjaro
- Browser: Firefox 109.0
- FreshRSS version: 1.18.1-dev
- Database version: Mysql 5.7
- PHP version: PHP 7.4
- Installation type: CPanel

**Additional context**
None
