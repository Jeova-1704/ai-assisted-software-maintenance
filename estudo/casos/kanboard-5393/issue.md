Use creator_id param in task api procedure - creation

The Task API creation procedure doesn't take into account the `creator_id` param, it [overrides](https://github.com/kanboard/kanboard/blob/b628f40a0b7d4eb8ffd4c7a273c11b481120dcf5/app/Api/Procedure/TaskProcedure.php#L104-L106) to the session user id.

Could be good if the value is not overrided, like this [recently change](https://github.com/kanboard/kanboard/pull/5349).
