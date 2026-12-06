[Bug] Some User Query searches in mark-as-read not being marked as read

### Describe the bug

Sometime between 24a4fcb5c3a001ee9810d7140f107160472fc1d5 (merge of https://github.com/FreshRSS/FreshRSS/pull/6886) and 6c58b90518c30a165db1ee8ea34e0f3d12c6c898 (merge of https://github.com/FreshRSS/FreshRSS/pull/6936), `search:` being used as part of per-feed mark-as-read stopped working consistently.

After updating and converting all escaped parentheses in all regex patterns to be unescaped (for the relevant PR), some, but not all, of the `search:` are not being applied from the per-feed mark-as-read.  This is verifiable as a mark-as-read bug because a few days later the exact mark-as-read pattern can be copy-pasted into the manual search box for the feed and unread entries published after the update are found matching the pattern (SQLite backend is used so the syntax is the same, and every line of the mark-as-read feed is manually ended with ` OR` specifically so it can be easily copy-pasted).   

This can be narrowed down to a few specific User Queries, but there appears to be nothing unique about the patterns that work vs the ones that don't.

Patterns that work properly list no unread Entries in the manual search but do list read Entries.  Patterns that don't work list unread Entries in the manual search.  

### To Reproduce

1. Define some User Queries to match a common set of terms
2. List `search:` for those User Queries in the per-feed mark-as-read
3. As a matter of convenience end every line in the mark-as-read with ` OR` so it can by copy-pasted into the manual search box to run the equivalent.
4. Note the date and time the mark-as-read was updated for the feed
5. Wait a few days
6. Copy the mark-as-read filter pattern for the feed
7. Open the manual search for just unread entries on the one feed
8. Paste in the mark-as-read filter pattern
9. Notice there are a number of unread entries matching the mark-as-read pattern that have been added since the mark-as-read pattern was updated (error)

### Expected behavior

The pattern in the per-feed mark-as-read marks the matching entries as read.  Copy-pasting the mark-as-read filter to the manual search of the feed should find no new unread entries from after the mark-as-read filter was updated. 

### FreshRSS version

1.25.0-dev

### Environment information

- Database version: SQLite
- PHP version: 8.3.10
- Installation type: Docker
- Web server type: whatever is built into the Alpine Dockerfile.
- Device: PC or Android Pixel Fold
- OS: N/A (OpenSUSE MicroOS)
- Browser: Firefox 131.0.2

### Additional context

Some of the `search:` seem to work and others don't.  I can't see anything unique between the ones that do and don't work.

Notably, the exact copy-paste of the mark-as-read filter into the manual search is finding unread entries in the feed that were posted well after the mark-as-read filter was setup (days later in fact).


Here's the full mark-as-read pattern for one of the feeds having a problem:
```
search:'Meets Visit' OR
search:'Art' OR
search:'Death' OR
search:'Entertainment' OR
search:'In Review' OR
search:'History' OR
search:'Interview' OR
search:'Opinion' OR
search:'Podcast' OR
search:'Sports' OR
search:'Timeline' OR
search:'You' OR
search:'Financial' OR
search:'Common AP'
```
Of these, the following are actually marking entries as read:
```
search:'Meets Visit' OR
search:'Death' OR
search:'Entertainment' OR
search:'In Review' OR
search:'Interview' OR
search:'Opinion' OR
search:'Podcast' OR
search:'Timeline' OR
search:'You' OR
search:'Common AP'
```
While these are not:
```
search:'Art OR
search:'History' OR
search:'Sports' OR
search:'Financial' OR
```
---

The patterns that aren't working to mark as read, but do work when used directly are:
`search:'Art'`:
```
intitle:/(?<!\b(to) )(?<!\b(for|the) )(?<!\b(help) )\bart(ist(s|ic))\b/i OR #/\bart(ist(s|ic)?|s)?\b/i OR intitle:'AP Photos' OR intitle:'photo collection' OR intitle:'photos of the week' OR intitle:'photo book' OR intitle:'photos:' OR #/(?<!vis-)photo(s|graph)/i OR intitle:/\bin pictures\b/i OR intitle:/^In Images\b/i OR inurl:/\/arts?\//i
```

`search:'History'`:
```
intitle:/today in history/i OR intitle:/\bon this day\b/i OR intitle:/\byears? on\b/i OR intitle:/\byear in review\b/i OR intitle:/\breview of the year\b/i
```

`search:'Sports'`:
```
( intitle:/\b(N[.]?(F|H)[.]?L[.]?|N[.]?B[.]?A[.]?|M[.]?L[.]?B[.]?|N[.]?C[.]?A[.]?A[.]?)\b(?! legend )/i !intitle:/\b(judge|case|indicted|indictment)\b/i ) OR intitle:/(Europa|Premier) League/i OR inurl:'/sports/' OR #/\bsports?\b/i OR #/(Europa|Premier) League/i OR inurl:'/soccer/' OR inurl:'/football/' OR inurl:'/baseball/' OR inurl:'/tennis/' OR inurl:'/golf/' OR #soccer OR #football OR #baseball OR #tennis OR #golf
```

`search:'Financial'`:
```
intitle:/\b(board|chairman) of\b/i OR  intitle:/\bequity\b/i OR intitle:/\b(financ(e|ial)s?|quarters?|stocks?|bonds?|markets|futures)\b/i OR  intitle:/\b(stock|bond) market\b/i OR  #finance OR #financial OR #stock OR #bond OR #market OR #futures OR  intitle:/(first|second|third|fourth) quarters?/i OR  intitle:/\bfunding round\b/i OR  intitle:/\b(net|gross) sales/i OR  intitle:/\b(revenue|stake|valuation|valued at)\b/i OR  intitle:/\bseries [A-Z]\b/i OR  intitle:/\b(up|down|rise(s| of)|falls?) [0-9]+%/i OR  intitle:/\byear (over|on) year\b/i OR  intitle:/\bYoY\b/i OR  intitle:/\by\/y\b/i OR  intitle:/\bIPO\b/ OR  intitle:/[$€£][0-9.]+( per |\/)share\b/i OR  intitle:/\bstock buyback\b/i OR  intitle:/([$€£]|&pound;)[0-9.]+(M|B)? ((funding|series) )?round\b/i OR intitle:/\bunion/i OR #/\bunion/i
```

---

These are the patterns that are working:  
`search:'Meets Visit'`:
```
intitle:/\bme(t|ets)\b/i OR intitle:/\b(to|will) meet\b/i OR intitle:/\bvisit(s|ed)\b/i OR intitle:/\b(to|will) visit\b/i  OR intitle:/\barrives (in|at)\b/i OR  intitle:/\bwill arrive (in|at)\b/i OR intitle:/\b will head to\b/i OR intitle:/\bhead(s|ed) to\b/i
````

`search:'Death'`:
```
intitle:/\bdies($| at\b)/i or intitle:/\bdead at\b/i OR #/obituar(y|ies)/i OR #/^deaths$/i OR intitle:/\btribute to\b/i OR intitle:/remember(ed|ing)/i OR intitle:/\bRequiem\b/i OR #/\brequiem\b/i
```

`search:'Entertainment'`:
```
#/\bmovies\b/i OR #/\bentertainment\b/i OR inurl:'/style/' OR inurl:'/books/' OR inurl:'/theater/' OR inurl:'/television/' OR inurl:'/movies/'
```

`search:'In Review'`:
```
intitle:/\bago today\b/i OR intitle:/(decades?|years?|months?|quarters?) (ago|past)/i OR ( intitle:/([0-9]+|reviewing|remembering) (decades?|years?|months?|quarters?)/i !intitle:/\b(given|sentenced|condemned)\b/i ) OR intitle:/\b(on|from) 20[0-2][0-9]/i OR intitle:/\bin review\b/i OR intitle:/\bremember(s|ed|ing)\b/i OR intitle:/\breview (of )?the (month|year|week)/i OR intitle:/(^|\bon )this (day|week|month)\b/i
```

`search:'Interview'`:
```
intitle:/^Meet\b/i OR intitle:/\bopens up about\b/i OR ( intitle:/\b([A-Z][a-z]+ ){2}(?i)(explains|discusses|jokes|chats)\b/ !intitle:/\b(judge|courts?|justice|client|president|prime minister)\b/i ) OR intitle:/\bchat about\b/i
```

`search:'Opinion'`:
```
inurl:/\/opinions?\//i OR #opinion OR intitle:/\bopinion\b/i
```

`search:'Podcast'`:
```
inurl:/\/podcast(s|er)?\//i OR #podcast OR intitle:/\bpodcast(s|er)\b/i
```

`search:'Timeline'`:
```
intitle:/\btimeline\b/i
```

`search:'You'`:
```
intitle:/\byour?\b(?!(.*?((\W['"])|(["'](\W|$)))))/i
```

`search:'Common AP'`:
```
intitle:'What We Know' OR  intitle:/[?]/ OR  intitle:/^Takeaways from\b/i OR  #lifestyle OR  intitle:/^A look at\b/i OR  intitle:/\bExplainer\b/i OR intitle:/^(this|these)\b/i OR  intitle:/^(who|what|why|how)\b/i OR intitle:/^stock market today:/i OR intitle:/\bthings to know about\b/i OR intitle:/AP Decision Notes: what to expect in\b/i
```
