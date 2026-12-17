import test from 'node:test';
import assert from 'node:assert/strict';
import { MORON_BOUNDARY, isInsideMoron } from '../js/territory.js';
import { validateCollection } from '../js/geojson.js';
import { IncidentStore } from '../js/incidents.js';
import { ProximityMonitor, distanceMeters } from '../js/proximity.js';

const center = [-58.6198, -34.6509];
const point = (id, categoryId, coordinates = center) => ({
  type: 'Feature', id, geometry: { type: 'Point', coordinates }, properties: { categoryId }
});
const collection = (...features) => ({ type: 'FeatureCollection', features });

test('el territorio acepta puntos interiores y su borde, no coordenadas externas', () => {
  assert.equal(isInsideMoron(center), true);
  assert.equal(isInsideMoron(MORON_BOUNDARY.geometry.coordinates[0][0]), true);
  assert.equal(isInsideMoron([0, 0]), false);
  assert.equal(isInsideMoron([NaN, 0]), false);
  const [west, south] = MORON_BOUNDARY.bbox;
  assert.equal(isInsideMoron([west, south]), false);
});

test('validación GeoJSON rechaza una coordenada inválida', () => {
  assert.throws(() => validateCollection(collection(point('x', 'calles', [200, 0])), ['Point']), TypeError);
});

test('filtro de incidentes mantiene los totales y no altera los datos', () => {
  let visible;
  const store = new IncidentStore({ setIncidents: value => { visible = value; } }, () => {});
  store.setData(collection(point('a', 'calles'), point('b', 'residuos')));
  store.setCategories(['calles']);
  assert.equal(store.getSummary().total, 2);
  assert.equal(store.getSummary().visible, 1);
  assert.equal(visible.features[0].id, 'a');
  store.setCategories([]);
  assert.equal(visible.features.length, 0);
  assert.throws(() => store.setData(collection(point('x', 'calles', [0, 0]))), RangeError);
  assert.throws(() => store.setData(collection(point('a', 'calles'), point('a', 'residuos'))), TypeError);
});

test('avisos de proximidad no se repiten mientras el usuario sigue dentro', () => {
  let now = 1;
  const alerts = [];
  const monitor = new ProximityMonitor({onAlert: item => alerts.push(item), onStatus: () => {}, now: () => now});
  monitor.setEnabled(true);
  monitor.setIncidents([point('a', 'calles')]);
  monitor.setPosition(center, 10);
  assert.equal(alerts.length, 1);
  assert.equal(distanceMeters(center, center), 0);
  now += 1000;
  monitor.setPosition(center, 10);
  assert.equal(alerts.length, 1);
  monitor.invalidate();
});
