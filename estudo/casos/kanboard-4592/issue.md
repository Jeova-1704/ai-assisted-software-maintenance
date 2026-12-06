No way to assign color_id to a Tag via the API

<!-- Please, read the documentation: https://docs.kanboard.org/ -->
<!-- Ask questions on the Forum: https://kanboard.discourse.group/ -->

### Actual behaviour
As per the [official doc](
https://docs.kanboard.org/en/latest/api/tags_procedures.html#createtag), when trying to create a Tag via the API, the request has to look like so:

```
{"jsonrpc":"2.0","method":"createTag","id":1775436017,"params":[33,"some tag"]}
```
Therefore, it is not possible to also assign a color to a Tag via the API, only through the webUI.

As a side note, i implemented the request to use named parameters, not a list, and it also worked:

```
{
    "jsonrpc": "2.0",
    "method": "createTag",
    "id": 1775436017,
    "params": {
        "project_id": 33
        "tag": 'some tag"
    }
}
```

### Expected behaviour
The way i expected it to work is to be able to add an optional field, called `color_id` (just as the getTag method returns this field):

```
{"jsonrpc":"2.0","method":"createTag","id":1775436017,"params":[33,"some tag", "yellow"]}
```

Or, again, using named parameters:

```
{
    "jsonrpc": "2.0",
    "method": "createTag",
    "id": 1775436017,
    "params": {
        "project_id": 33
        "tag": 'some tag"
        "color_id": 'yellow"    
    }
}
```

- Kanboard version: v1.2.15
- Database type and version:  mysql, 10.5.5-MariaDB-1:10.5.5+maria~focal
- PHP version: 7.3.19
- OS:  Linux 5.4.55-1-pve
- Browser: Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:80.0) Gecko/20100101 Firefox/80.0
