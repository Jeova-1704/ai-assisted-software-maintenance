[Feature]: Improve task text search across title, description, and comments

### Feature Summary

Improve task text search so users can search across title, description, and comments.

### What problem does this feature solve?

Today, unqualified task search matches the title only. That makes it hard to find tasks when the relevant text is in the description or in a comment.

There is historical discussion in #3100 about title-vs-description search behavior, but that issue is closed and did not cover comments or configuration options.

For my use case, comments are essential. Searching comments is what makes this meaningfully different from simpler task tools. The advanced search syntax already allows field-specific filters such as `comment:"..."`, but those work as narrowing tools. They do not solve the broader expectation of “search this task text everywhere relevant”.

### Proposed Solution

Related previous discussion: #3100

There seem to be three reasonable implementation options:

1. Toggleable setting

Add an application setting that controls the default behavior of unqualified task search.

- disabled: current behavior, title-only
- enabled: bare search matches across title, description, and comments

This preserves backward compatibility while allowing administrators to opt into the broader and more intuitive search behavior.

2. `text:`

Add an explicit operator such as `text:` (or `any:`) that searches across:

- task title
- task description
- task comments

This is less disruptive than changing the default, but it requires users to remember and type a special operator just to get the expected “search task text” behavior.

3. Change default

Change unqualified search globally so a plain search term matches across title, description, and comments for every installation.

This is the simplest user-facing behavior, but it is also the most behavior-changing option for existing users.

### Alternatives Considered

Current workaround:

- `desc:"text"` for descriptions
- `comment:"text"` for comments

However, this is not equivalent to a single broad text search because the filters are field-specific and combine with `AND`.

A local patch or plugin can solve this for one installation, but it would be useful to have an upstream-supported approach.

### Additional Context

The main use case is finding a string regardless of whether it appears in:

- the task title
- the task description
- a task comment

My preferred solution is option 1: a toggleable setting. That keeps backward compatibility for existing installations while allowing administrators to make bare search behave the way many users would naturally expect.

If maintainers prefer a narrower first step, option 2 (`text:`) would still be useful, but it is less desirable than a configurable default.
