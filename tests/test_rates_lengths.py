import json
import tempfile
import unittest
from pathlib import Path

from rates.final_report import write_final_report
from rates.lengths import junction_overlaps
from rates.run_spf import DATA, read


def square(cx, cy, half=18.0):
    return dict(type='Polygon', coordinates=[[[cx - half, cy - half], [cx + half, cy - half], [cx + half, cy + half],
                                              [cx - half, cy + half], [cx - half, cy - half]]])


def feature(properties, geometry):
    return dict(type='Feature', properties=properties, geometry=geometry)


def metres(lon, lat):
    return lon, lat


class OverlapTests(unittest.TestCase):
    def setUp(self):
        # A corridor along the x axis from 0 to 100 m; its polygon is a 36 m wide band.
        corridor = dict(id='C', type='corridor', nodes=['n1', 'n2'])
        self.units = [feature(corridor, dict(type='Polygon', coordinates=[[[0, -18], [100, -18], [100, 18], [0, 18], [0, -18]]])),
                      feature(dict(id='J', type='intersection', nodes=['jn']), square(0, 0, 10))]
        self.axes = [feature(dict(unit='C'), dict(type='LineString', coordinates=[[0, 0], [100, 0]]))]
        self.segments = [dict(way='w', nodes=['jn', 'x'], coords=[(0, 0), (0, 50)], tags={'highway': 'residential'})]

    def run_overlaps(self, **kw):
        import rates.lengths as lengths
        return lengths.junction_overlaps(self.units, self.axes, self.segments, project=metres, **kw)

    def test_axis_inside_a_circle_is_measured(self):
        # The circle of 10 m radius around (0, 0) covers the first 10 m of the axis.
        self.assertAlmostEqual(self.run_overlaps()['C'], 10.0, places=6)

    def test_polygon_without_the_circle_has_no_overlap(self):
        # Same level: the support build already removed the circle from the corridor polygon.
        self.units[0]['geometry'] = dict(type='Polygon', coordinates=[[[10, -18], [100, -18], [100, 18], [10, 18], [10, -18]]])
        self.assertEqual(self.run_overlaps(), {})

    def test_far_junction_does_not_overlap(self):
        self.segments[0]['coords'] = [(500, 500), (500, 550)]
        self.assertEqual(self.run_overlaps(), {})

    @unittest.skipUnless((DATA / 'support' / 'units.geojson').is_file(), 'prepared inputs not installed')
    def test_real_data_overlap_is_small_and_never_above_the_reference_length(self):
        from rates.lengths import load_overlaps
        overlap = load_overlaps(DATA / 'support', read)
        reference = {f['properties']['id']: f['properties'].get('reference_km') or 0
                     for f in read(DATA / 'support' / 'units.geojson')['features']}
        self.assertTrue(overlap)
        self.assertTrue(all(0 < m <= reference[u] * 1000 + 1e-6 for u, m in overlap.items()))
        self.assertLess(sum(overlap.values()), 0.01 * 1000 * sum(reference.values()))


class FinalReportTests(unittest.TestCase):
    def summary(self):
        road = {r: dict(estimado=dict(n=2, km=1.5), imputado=dict(n=1, km=0.01),
                        desconocido=dict(n=3, km=0.0, km_referencia=0.02)) for r in
                ('principal', 'conexion', 'local', 'calmada', 'otro')}
        group = dict(elasticidad=dict(beta=0.7, se=0.06, low=0.58, high=0.82, contains_one=False),
                     por_grupo_de_via=road,
                     tasas=dict(mediana=2.0, p99=30.0, maximo=100.0, por_encima_de_100_medianas=0, imputadas_maximo=None),
                     accidentes_en_corredores_sin_longitud_tras_solape={'2024': 1.0, '2025': 0.5}, k=0.7, converge=True)
        return dict(solape=dict(corredores_con_solape=5, metros_solapados=50.0, km_referencia_total=10.0,
                                corredores_del_ajuste_con_solape=4, corredores_que_pasan_a_excluidos=2,
                                km_de_referencia_de_esos=0.01, ajuste_con_denominador_no_valido=7,
                                km_ajuste_con_denominador_no_valido=0.5),
                    grupos={g: group for g in ('motorised', 'cycling', 'pedestrian')}, longitud_libre=True,
                    asignacion='cascada', estado='validated')

    def test_report_has_every_required_figure(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / 'corredores_resumen.json').write_text(json.dumps(self.summary()), encoding='utf-8')
            text = write_final_report(folder)
            self.assertTrue((Path(folder) / 'INFORME_CORREDORES_FINAL.md').is_file())
        for token in ('metros solapados', '0.700', '[0.580, 0.820]', 'estimados', 'imputados', 'desconocidos',
                      'principal', 'La validación aún no se ha ejecutada'):
            self.assertIn(token, text)

    def test_report_is_skipped_without_summary(self):
        with tempfile.TemporaryDirectory() as folder:
            self.assertIsNone(write_final_report(folder))


if __name__ == '__main__':
    unittest.main()
