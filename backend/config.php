<?php

declare(strict_types=1);

/** El token de activación nunca se versiona. Una instalación pública debe
 * usar MORON_APP_ENV=production y un ADMIN_SETUP_TOKEN temporal.
 * Una instalación XAMPP local puede usar backend/setup.local.php (ignorado).
 */
$setupTokenFromEnvironment = getenv('ADMIN_SETUP_TOKEN');

$host = strtolower((string) ($_SERVER['HTTP_HOST'] ?? ''));
$remote = (string) ($_SERVER['REMOTE_ADDR'] ?? '');
$appEnvironment = strtolower((string) (getenv('MORON_APP_ENV') ?: ''));

$localHost = preg_match('/^(?:localhost|127\.0\.0\.1|\[::1\])(?::[0-9]+)?$/D', $host) === 1;
$isLocalEnvironment = $appEnvironment !== 'production'
    && $localHost
    && in_array($remote, ['127.0.0.1', '::1'], true);

$setupToken = $setupTokenFromEnvironment;

if ($setupTokenFromEnvironment === false && $isLocalEnvironment) {
    $localFile = __DIR__ . '/setup.local.php';
    if (is_file($localFile)) {
        $setupToken = require $localFile;
    }
}

$enabled = is_string($setupToken) && strlen($setupToken) >= 32;
define('ADMIN_SETUP_TOKEN', $enabled ? $setupToken : '');
define('ADMIN_SETUP_ENABLED', $enabled);
define('SESSION_DURATION_MS', 8 * 60 * 60 * 1000);
