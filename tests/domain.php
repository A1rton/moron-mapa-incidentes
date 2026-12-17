<?php
declare(strict_types=1);
require_once __DIR__ . '/../backend/incident_helpers.php';

function check(bool $ok, string $message): void {
    if (!$ok) {
        fwrite(STDERR, "ERROR: {$message}\n");
        exit(1);
    }
}

$center = [-58.6198, -34.6509];
$boundary = json_decode(file_get_contents(__DIR__ . '/../data/moron.geojson'), true);
$first = $boundary['features'][0]['geometry']['coordinates'][0][0];
check(is_inside_moron(...$center), 'punto interior');
check(is_inside_moron(...$first), 'borde del partido');
check(!is_inside_moron(0.0, 0.0), 'punto exterior: regresión de anillo cerrado');
check(!is_inside_moron(-58.667381, -34.704543088), 'esquina de caja fuera del polígono');
check(!point_on_segment(4.0, 4.0, [1.0, 1.0], [1.0, 1.0]), 'arista degenerada');

$record = ['title' => 'Prueba', 'address' => 'Lugar sintético', 'description' => 'Registro de prueba', 'categoryId' => 'calles', 'longitude' => $center[0], 'latitude' => $center[1]];
check(validate_incident($record)['status'] === 'active', 'estado inicial');
foreach ([['longitude' => 0.0, 'latitude' => 0.0], ['categoryId' => 'invalida'], ['status' => 'archived']] as $invalid) {
    try {
        validate_incident(array_replace($record, $invalid));
        check(false, 'entrada inválida aceptada');
    } catch (IncidentApiException $error) {
        check($error->status === 400, 'código de validación');
    }
}
$_SERVER['SCRIPT_NAME'] = '/moron/api/admin/incidents.php';
check(app_url('/api/photos.php') === '/moron/api/photos.php', 'ruta relativa');
check(app_cookie_path() === '/moron/', 'ruta de cookie');
echo "OK: territorio, validación y rutas\n";
