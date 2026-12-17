<?php
declare(strict_types=1);
require_once '/var/www/html/backend/security.php';
require_once '/var/www/html/backend/incident_helpers.php';

if (getenv('MORON_PORTFOLIO_DEMO') !== '1' || getenv('DB_USER') !== 'moron_demo') {
    throw new RuntimeException('Solo se permite sembrar en un contenedor de demo.');
}
$secret = getenv('DEMO_ADMIN_PASSWORD');
if (!is_string($secret) || strlen($secret) < 14 || strlen($secret) > 128) {
    throw new RuntimeException('Configurá una contraseña de demo entre 14 y 128 caracteres.');
}
$pdo = db();
if ($pdo->query('SELECT COUNT(*) FROM admins')->fetchColumn() != 0 ||
    $pdo->query('SELECT COUNT(*) FROM incidents')->fetchColumn() != 0) {
    throw new RuntimeException('La base de demostración debe estar vacía.');
}
$pdo->beginTransaction();
try {
    $pdo->prepare('INSERT INTO admins (id,password_hash,created_at) VALUES (1,?,?)')
        ->execute([password_hash_moron($secret), now_ms()]);
    $samples = [
        ['DEMO · Luminaria', 'alumbrado', -58.6198, -34.6509, 'LUMINARIA'],
        ['DEMO · Calzada', 'calles', -58.6280, -34.6530, 'CALZADA'],
        ['DEMO · Residuos', 'residuos', -58.6130, -34.6465, 'RESIDUOS'],
    ];
    foreach ($samples as [$title,$category,$lon,$lat,$label]) {
        if (!is_inside_moron($lon,$lat)) throw new RuntimeException('Punto de prueba fuera del territorio.');
        // A deliberately illustrated, visibly fictional fixture, never a photo of a real incident.
        $img = imagecreatetruecolor(640, 360);
        $bg = imagecolorallocate($img, 9, 26, 39);
        $accent = imagecolorallocate($img, 61, 226, 226);
        $white = imagecolorallocate($img, 239, 246, 248);
        imagefill($img, 0, 0, $bg);
        imagerectangle($img, 32, 32, 608, 328, $accent);
        imagestring($img, 5, 55, 68, 'MORON / PORTAFOLIO', $accent);
        imagestring($img, 5, 55, 170, 'EJEMPLO FICTICIO: ' . $label, $white);
        imagestring($img, 3, 55, 290, 'NO ES UNA DENUNCIA REAL', $accent);
        ob_start(); imagepng($img); $bytes = ob_get_clean(); imagedestroy($img);
        $id = create_uuid(); $photo = create_uuid(); $now = now_ms();
        $pdo->prepare('INSERT INTO photo_blobs (id,mime,bytes) VALUES (?,?,?)')
            ->execute([$photo,'image/png',$bytes]);
        $pdo->prepare('INSERT INTO incidents (id,title,category_id,address,description,longitude,latitude,status,photo_id,photo_mime,photo_size,created_at,updated_at) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)')
            ->execute([$id,$title,$category,'Ubicación simulada','Registro ilustrativo para evaluar la aplicación. No representa un incidente real.',
                $lon,$lat,'active',$photo,'image/png',strlen($bytes),$now,$now]);
    }
    $pdo->commit();
    echo "Cuenta y registros de demostración inicializados.\n";
} catch (Throwable $error) {
    $pdo->rollBack();
    throw $error;
}
