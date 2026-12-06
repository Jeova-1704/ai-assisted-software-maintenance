[Bug] Counting of category feeds is incorrect in the sidebar

### Describe the bug

After upgrading to 1.28.0, the counting of the category feeds is wrong. The counting of unread articles per feeds is correct, but the counting of the categories are off. Not sure if that counts any other already read articles though.

See this example below.

<img width="280" height="156" alt="Image" src="https://github.com/user-attachments/assets/91c834ce-c4b5-48df-964d-4250d2c98a90" />

### To Reproduce

1. Open FreshRSS on a browser
2. Observe the left panel

### Expected behavior

Should not change from 1.27, and only sum up the counts of the unread articles from each category.

### FreshRSS version

1.28.0

### System information

- Installation type: Docker, FreshRSS image
- OS: Archlinux
- Browser: Firefox 146.0.1 (64 bits)

### Additional context

As always, thanks for your work on FreshRSS, and merry Xmax ;p
