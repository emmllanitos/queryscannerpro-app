from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .getFindQuery import extQuery
from .models import QueryFile


class ExtQueryTests(TestCase):
    def test_extrae_tablas_de_from_y_join(self):
        sql = "SELECT * FROM ventas v JOIN clientes c ON v.id = c.id;"
        result = extQuery(sql)
        self.assertEqual(len(result["table"]), 1)
        tablas = {t.strip() for t in result["table"][0]["tables"].split(",")}
        self.assertEqual(tablas, {"VENTAS", "CLIENTES"})

    def test_varias_consultas_y_esquema(self):
        sql = "select a from db.t1;\nSELECT b FROM t2;"
        result = extQuery(sql)
        self.assertEqual([q["id"] for q in result["table"]], [1, 2])
        self.assertEqual(result["table"][0]["tables"], "DB.T1")
        self.assertEqual(result["table"][1]["tables"], "T2")

    def test_sin_consultas(self):
        self.assertEqual(extQuery("UPDATE t SET a = 1;"), {"table": []})


class ProcesarArchivoTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_procesa_y_guarda(self):
        r = self.client.post('/qsp/api/file/', {
            'filename': 'consulta.sql', 'content': 'SELECT * FROM t1;', 'user': 'ana'})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()['status'], 'success')
        guardado = QueryFile.objects.get(id=r.json()['query_id'])
        self.assertEqual(guardado.result['table'][0]['tables'], 'T1')

    def test_campos_vacios(self):
        r = self.client.post('/qsp/api/file/', {'filename': ' ', 'content': 'x', 'user': 'ana'})
        self.assertEqual(r.status_code, 400)


class PermisosTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.registro = QueryFile.objects.create(
            filename='a.sql', result={'table': []}, user='ana')
        self.url = f'/qsp/api/db/{self.registro.id}/'

    def test_lectura_publica(self):
        self.assertEqual(self.client.get('/qsp/api/db/').status_code, 200)
        self.assertEqual(self.client.get(self.url).status_code, 200)

    def test_anonimo_no_puede_modificar(self):
        self.assertEqual(self.client.delete(self.url).status_code, 403)
        self.assertEqual(self.client.patch(self.url, {'user': 'x'}).status_code, 403)
        self.assertTrue(QueryFile.objects.filter(id=self.registro.id).exists())

    def test_autenticado_puede_borrar(self):
        self.client.force_authenticate(User.objects.create_user('admin'))
        self.assertEqual(self.client.delete(self.url).status_code, 204)


class DocsTests(TestCase):
    def test_documentacion_disponible(self):
        self.assertEqual(self.client.get('/qsp/docs/').status_code, 200)
        self.assertEqual(self.client.get('/qsp/schema/').status_code, 200)
