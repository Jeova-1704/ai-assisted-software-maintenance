"My activity stream" modal displays contents of Overview instead

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

<!-- Please, read the documentation: https://docs.kanboard.org/ -->

### Actual behaviour

Clicking on "My activity stream" in the dashboard opens a modal containing the main contents of the "Overview" page (project list and tasks for each).

This occurs only if URL rewriting is enabled; the URL path is `/dashboard/activity`.  With URL rewriting disabled, the path `/?controller=ActivityController&action=user` correctly displays the user's recent activity.

This appears to be an issue introduced after 1.2.27 (on 1.2.27 it works without issue).

### Expected behaviour

Clicking on "My activity stream" displays the user's activity stream.

### Steps to reproduce

1. Ensure that `ENABLE_URL_REWRITE` is defined as `true`.
2. Navigate to dashboard.
3. Click "My activity stream".

### Logs

<details>
<summary>Debug log on performing step 3; SQL queries omitted (click to expand)</summary>

```
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\Runner::executeMiddleware
[2023-04-20 14:58:36] [debug] Subscriber executed: Kanboard\Subscriber\BootstrapSubscriber::execute
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\BaseMiddleware::next => Kanboard\Middleware\AuthenticationMiddleware
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\BaseMiddleware::next => Kanboard\Middleware\PostAuthenticationMiddleware
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\BaseMiddleware::next => Kanboard\Middleware\ApplicationAuthorizationMiddleware
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\BaseMiddleware::next => Kanboard\Middleware\ProjectAuthorizationMiddleware
[2023-04-20 14:58:36] [debug] Kanboard\Core\Controller\Runner::executeController => \Kanboard\Controller\DashboardController::show
[2023-04-20 14:58:36] [debug] APP: nb_queries=51
[2023-04-20 14:58:36] [debug] APP: rendering_time=0.058357000350952
[2023-04-20 14:58:36] [debug] APP: memory_usage=1.63M
[2023-04-20 14:58:36] [debug] APP: uri=/dashboard/activity
[2023-04-20 14:58:36] [debug] ###############################################
```

</details>

### Configuration

Installed as a Podman container from ghcr.io/kanboard/kanboard

- Kanboard version: 1.2.28 <!-- provide exact version (not master or main) -->
- Database type and version: SQLite 3.40.1
- PHP version:  8.1.17
- OS: Linux
- Browser: Firefox 111.0
