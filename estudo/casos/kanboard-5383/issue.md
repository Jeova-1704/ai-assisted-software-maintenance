Malformed API response

### Checklist

- [ x] I verified that Kanboard is correctly installed
- [ x] I verified that the problem does not come from a plugin
- [ x] I verified that the problem is not already reported
- [ x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

### Actual behavior

The project API call "getProjectByName" returns a malformed response when searching for a project name that does not exist in the kanboard database. The response string starts with HTML and ends with Json.

```
<br /><b>Warning</b>:  Trying to access array offset on value of type null in <b>/var/www/app/app/Api/Procedure/ProjectProcedure.php</b> on line <b>25</b><br />{"jsonrpc":"2.0","result":null,"id":"56b2c799-0d7b-45e9-8922-8618e66b4a6a"}
```

### Expected behavior

```
----------  send request  ---------->
{
  "jsonrpc" : "2.0",
  "method" : "getProjectByName",
  "id" : "dc839cf7-9668-4f9c-ab7a-0eb1f8c67533",
  "params" : {
    "name" : "project82fd8d3e-5027-4152-b399-686300fdb6fd"
  }
}
<----------  get response  ----------
{
  "jsonrpc" : "2.0",
  "result" : null,
  "id" : "dc839cf7-9668-4f9c-ab7a-0eb1f8c67533"
}
```

### Steps to reproduce

In one of my Unit tests against the project API. I spin up a Docker container kanboard/kanboard:v1.2.18 and start an integration test.

When checking that a given project name does not exist in the database. I get different responses from different Docker container versions.

#### For Docker container v1.2.18 and lower

Everything works as expected

#### For Docker container v1.2.19 to v1.2.21

A PHP Notice shows in the docker console output.

```
Creating network "kanboard_default" with driver "bridge"
Creating kanboard_maven_1
Creating kanboard_kanboard_1
Attaching to kanboard_maven_1, kanboard_kanboard_1
kanboard_1  | Generating a RSA private key
kanboard_1  | ..........................................+++++
kanboard_1  | ................+++++
kanboard_1  | writing new private key to '/etc/nginx/ssl/kanboard.key'
kanboard_1  | -----
kanboard_1  | PHP message: PHP Notice:  Trying to access array offset on value of type null in /var/www/app/app/Api/Procedure/ProjectProcedure.php on line 25"
kanboard_1  | 2023/11/29 11:56:42 [error] 16#16: *1 FastCGI sent in stderr: "PHP message: PHP Notice:  Trying to access array offset on value of type null in /var/www/app/app/Api/Procedure/ProjectProcedure.php on line 25" while reading response header from upstream, client: 172.19.1.1, server: localhost, request: "POST /jsonrpc.php HTTP/1.1", upstream: "fastcgi://unix:/var/run/php-fpm.sock:", host: "172.19.1.1"
```
#### For Docker container 1.2.22

The API returns the malformed HTML + Json response which crashes my Java Jason Parser.

```
<br /><b>Warning</b>:  Trying to access array offset on value of type null in <b>/var/www/app/app/Api/Procedure/ProjectProcedure.php</b> on line <b>25</b><br />{"jsonrpc":"2.0","result":null,"id":"56b2c799-0d7b-45e9-8922-8618e66b4a6a"}
```
#### For Docker container 1.2.33

The malformed response still exists in the current version.

### Configuration

- Kanboard version: see above
- Database type and version: Docker container
- PHP version: Docker container
- OS: Docker container
- Browser: None, API request
