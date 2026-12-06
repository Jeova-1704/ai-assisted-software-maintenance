Translations will be lost when notifying users in a notification plugin

### Checklist

- [x] I verified that Kanboard is correctly installed
- [x] I verified that the problem does not come from a plugin
- [x] I verified that the problem is not already reported
- [x] I understand that Kanboard is in maintenance mode. It doesn't mean it's abandoned, but there is no significant feature development

### Actual behaviour
Translations will be unloaded before notifying users. But only translations in folder `app/Locale` will be reloaded after that. The translations in a plugin are lost.

`app/Model/UserNotificationModel.php` :
```php
public function sendUserNotification(array $user, $event_name, array $event_data)
{
    Translator::unload();

    // Use the user language otherwise use the application language (do not use the session language)
    if (! empty($user['language'])) {
        Translator::load($user['language']);
    } else {
        Translator::load($this->configModel->get('application_language', 'en_US'));
    }

    foreach ($this->userNotificationTypeModel->getSelectedTypes($user['id']) as $type) {
        $this->userNotificationTypeModel->getType($type)->notifyUser($user, $event_name, $event_data);
    }

    // Restore locales
    $this->languageModel->loadCurrentLanguage();
}
```

`app/Core/Translator.php`:
```php
public static function load($language, $path = '')
{
    if ($path === '') {
        $path = self::getDefaultFolder();
    }

    $filename = implode(DIRECTORY_SEPARATOR, array($path, $language, 'translations.php'));

    if (file_exists($filename)) {
        self::$locales = array_merge(self::$locales, require($filename));
    }
}
```
```php
public static function getDefaultFolder()
{
    return implode(DIRECTORY_SEPARATOR, array(__DIR__, '..', 'Locale'));
}
```
