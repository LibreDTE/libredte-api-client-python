#
# LibreDTE: Python API Client.
# Copyright (C) LibreDTE <https://www.libredte.cl>
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU Lesser General Public License as published by
# the Free Software Foundation, either version 3 of the License, or (at your
# option) any later version.
#
# This program is distributed in the hope that it will be useful, but
# WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY
# or FITNESS FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public
# License for more details.
#
# You should have received a copy of the GNU Lesser General Public License
# along with this program. If not, see
# <https://www.gnu.org/licenses/lgpl.html>.
#

"""
Tests of the URL that the client builds for each request, without network.

    python tests/run.py api_client.test_url
"""

import base64
import os
import unittest
from unittest.mock import Mock, patch
from urllib.parse import ParseResult, parse_qs, urlparse

import requests

from libredte.api_client import ApiClient, ApiException
from libredte.api_client.cobros import Cobros
from libredte.api_client.dte import Dte
from libredte.api_client.sistema import Moneda

REQUEST = 'libredte.api_client.requests.Session.request'
HASH = '0' * 32
URL = 'https://libredte.invalid'


class TestUrl(unittest.TestCase):

    """Path and parameters of the URL of the requests."""

    def setUp(self) -> None:
        """Prepare a successful response, without environment variables."""
        entorno = patch.dict(os.environ, {}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.response = Mock(spec=requests.Response)
        self.response.status_code = 200

    def url_solicitada(self, request: Mock) -> ParseResult:
        """Get the URL that requests.request was called with."""
        url: object = request.call_args.args[1]
        if not isinstance(url, str):
            self.fail(f'La URL solicitada no es un texto: {url!r}')
        return urlparse(url)

    def test_filtro_vacio_se_envia(self) -> None:
        """A filter with an empty value is kept in the URL."""
        with patch(REQUEST, return_value=self.response) as request:
            Dte(HASH, URL).get_dte_real(33, 1, 76192083, {'formato': ''})
        url = self.url_solicitada(request)
        self.assertEqual(url.path, '/api/dte/dte_emitidos/info/33/1/76192083')
        self.assertEqual(
            parse_qs(url.query, keep_blank_values=True),
            {'formato': [''], '_version': ['v1']},
        )

    def test_filtros_booleanos_como_1_y_0(self) -> None:
        """Booleans are sent as 1 and 0: "False" is true in PHP."""
        with patch(REQUEST, return_value=self.response) as request:
            Dte(HASH, URL).emitir_dte_real(
                {'dte': 33},
                {'email': False, 'normalizar': True},
            )
        query = parse_qs(self.url_solicitada(request).query)
        self.assertEqual(query['email'], ['0'])
        self.assertEqual(query['normalizar'], ['1'])

    def test_valores_de_la_ruta_se_escapan(self) -> None:
        """A '+' of a base64 code does not reach the server as a space."""
        with patch(REQUEST, return_value=self.response) as request:
            Cobros(HASH, URL).get_cobro_info('ab+c=', 76192083)
        self.assertEqual(
            self.url_solicitada(request).path,
            '/api/pagos/cobros/info/ab%2Bc%3D/76192083',
        )

    def test_valor_que_cambia_la_ruta_se_rechaza(self) -> None:
        """A value cannot take the request to another API resource."""
        dte = Dte(HASH, URL)
        for codigo in (
            '../../../../dte_emitidos/eliminar/33/10',
            '..',
            '.',
            '',
            'a/b',
        ):
            with (
                self.subTest(codigo=codigo),
                patch(REQUEST, return_value=self.response) as request,
            ):
                with self.assertRaises(ApiException):
                    dte.get_dte_temporal(1, 33, codigo, 76192083)
                request.assert_not_called()

    def test_url_base_con_barra_final(self) -> None:
        """A base URL ending in '/' does not produce '//' in the path."""
        with patch(REQUEST, return_value=self.response) as request:
            Dte(HASH, URL + '/').get_xml_dte_real(33, 1, 76192083)
        self.assertEqual(
            self.url_solicitada(request).path,
            '/api/dte/dte_emitidos/xml/33/1/76192083',
        )

    def test_datos_vacios_se_envian(self) -> None:
        """An empty object is sent as {} (the API expects a JSON object)."""
        with patch(REQUEST, return_value=self.response) as request:
            Dte(HASH, URL).get_dte_emitidos(76192083, {})
        self.assertEqual(request.call_args.kwargs['data'], '{}')

    def test_tasa_de_cambio_sin_fecha(self) -> None:
        """Without a date, the path omits it and the API uses today's date."""
        with patch(REQUEST, return_value=self.response) as request:
            Moneda(HASH, URL).get_moneda_cambios('CLP')
        self.assertEqual(
            self.url_solicitada(request).path,
            '/api/sistema/general/moneda_cambios/tasa/USD/CLP',
        )


class TestCreateLink(unittest.TestCase):

    """Links to the LibreDTE web platform."""

    def setUp(self) -> None:
        """Prepare a client without environment variables."""
        entorno = patch.dict(os.environ, {}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.client = ApiClient(HASH, URL)

    def test_rut_con_digito_verificador(self) -> None:
        """Accept the RUT with check digit, like set_contribuyente."""
        self.assertEqual(
            self.client.create_link(None, '76.192.083-9'),
            f'{URL}/dte/contribuyentes/seleccionar/76192083',
        )

    def test_rut_explicito_invalido(self) -> None:
        """An explicit invalid RUT is an error, not the client's RUT."""
        self.client.set_contribuyente(76192083)
        invalidos: tuple[int | str, ...] = ('', 0, False, True, '1-2-3')
        for rut in invalidos:
            with self.subTest(rut=rut), self.assertRaises(ApiException):
                self.client.create_link(None, rut)

    def test_sin_rut_usa_el_del_cliente(self) -> None:
        """Without a RUT, the link uses the client's taxpayer."""
        self.client.set_contribuyente('76192083-9')
        self.assertEqual(
            self.client.create_link(None),
            f'{URL}/dte/contribuyentes/seleccionar/76192083',
        )

    def test_url_base_con_barra_final(self) -> None:
        """A base URL ending in '/' does not produce '//' in the link."""
        client = ApiClient(HASH, URL + '/')
        self.assertEqual(
            client.create_link(None, 76192083),
            f'{URL}/dte/contribuyentes/seleccionar/76192083',
        )

    def test_recurso_en_base64_se_escapa(self) -> None:
        """The '+' of base64 is escaped so it does not arrive as a space."""
        recurso = '>>>'
        recurso_base64 = base64.b64encode(recurso.encode()).decode()
        self.assertIn('+', recurso_base64)
        self.assertEqual(
            self.client.create_link(recurso, 76192083),
            f'{URL}/dte/contribuyentes/seleccionar/76192083/'
            + recurso_base64.replace('+', '%2B'),
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
