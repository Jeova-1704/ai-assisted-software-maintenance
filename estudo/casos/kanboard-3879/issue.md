JSON-RPC: batch returns wrong result on error

### Actual behaviour

1. Make a batch call with several requests.
2. One of the requests should fail.
3. This leads to the whole batch request failure, returning single response instead of the array of responses.

For example,  call a batch with `getVersion` and `getProjectById` requests. Project with given `project_id` does not exist:

```
--> [
    {"jsonrpc": "2.0", "id": 1, "method": "getVersion"},
    {"jsonrpc": "2.0", "id": 2, "method": "getProjectById", "params": {"project_id": "7"}}
]
```

Server returns single response with access error:

```
<-- {"jsonrpc": "2.0", "error": {"code": 403, "message": "Forbidden"}, "id": null}
```


### Expected behaviour

According to [JSON-RPC spec](http://www.jsonrpc.org/specification#batch) batch should return array of responses even if any of those fail. See their example named "rpc call Batch".

In my example I would expect something like:

```
<-- [
    {"jsonrpc": "2.0", "id": 1, "result": "1.2.3"},
    {"jsonrpc": "2.0", "id": 2, "error": {"code": 403, "message": "Forbidden"}}
]
```
