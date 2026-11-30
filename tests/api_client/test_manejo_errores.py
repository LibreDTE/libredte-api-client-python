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
Tests of the error handling of ApiClient, without network.

The request errors (connection, timeout) and the HTTP responses with an
error must be raised as ApiException, with a clear message.

    python tests/run.py api_client.test_manejo_errores
"""

import os
import unittest
from unittest.mock import Mock, patch

import requests

from libredte.api_client import ApiClient, ApiException

REQUEST = 'libredte.api_client.requests.Session.request'


def respuesta_con_error(status_code: int) -> Mock:
    """Build an HTTP error response whose raise_for_status raises HTTPError."""
    response = Mock(spec=requests.Response)
    response.status_code = status_code
    response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        response=response,
    )
    return response


class TestManejoDeErrores(unittest.TestCase):

    """The API errors are raised as ApiException."""

    def setUp(self) -> None:
        """Prepare a client with a valid hash, independent of the variables."""
        # Without environment variables: the LIBREDTE_RUT or LIBREDTE_AMBIENTE
        # of whoever runs the tests must not affect the client.
        entorno = patch.dict(os.environ, {}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.client = ApiClient('0' * 32, 'https://libredte.invalid')

    def test_error_de_conexion(self) -> None:
        """A connection error is ApiException, not TypeError."""
        error = requests.exceptions.ConnectionError('sin red')
        with (
            patch(REQUEST, side_effect=error),
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.get('dte/contribuyentes/info/76192083')
        self.assertEqual(
            str(contexto.exception),
            '[LibreDTE] Error de conexión: sin red',
        )
        self.assertIs(contexto.exception.__cause__, error)

    def test_error_de_timeout(self) -> None:
        """A timeout is ApiException with its own message."""
        error = requests.exceptions.Timeout('sin respuesta')
        with (
            patch(REQUEST, side_effect=error),
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.post('dte/documentos/emitir', data={'dte': 33})
        self.assertEqual(
            str(contexto.exception),
            '[LibreDTE] Error de timeout: sin respuesta',
        )

    def test_timeout_de_conexion(self) -> None:
        """A ConnectTimeout is reported as a timeout, not as a connection."""
        error = requests.exceptions.ConnectTimeout('sin respuesta')
        with (
            patch(REQUEST, side_effect=error),
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.get('dte/contribuyentes/info/76192083')
        self.assertEqual(
            str(contexto.exception),
            '[LibreDTE] Error de timeout: sin respuesta',
        )

    def test_datos_que_no_se_pueden_codificar(self) -> None:
        """A circular reference in the data is ApiException."""
        datos: dict[str, object] = {}
        datos['propio'] = datos
        with (
            patch(REQUEST) as request,
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.post('dte/documentos/emitir', data=datos)
        self.assertTrue(
            contexto.exception.message.startswith(
                'Error al codificar los datos en JSON:',
            ),
        )
        request.assert_not_called()

    def test_error_http_con_mensaje_json(self) -> None:
        """The message is the JSON 'message' field and the code is the HTTP."""
        response = respuesta_con_error(400)
        cuerpo = {'message': 'RUT inválido.', 'campo': 'rut'}
        response.json.return_value = cuerpo
        with (
            patch(REQUEST, return_value=response),
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.get('dte/contribuyentes/info/1')
        self.assertEqual(contexto.exception.code, 400)
        self.assertEqual(contexto.exception.message, 'RUT inválido.')
        # The full JSON object is available in the parameters
        self.assertEqual(contexto.exception.params, cuerpo)

    def test_error_http_sin_json(self) -> None:
        """If the body is not JSON, the message includes the received text."""
        response = respuesta_con_error(502)
        response.json.side_effect = requests.exceptions.JSONDecodeError(
            'Expecting value',
            '<html>Bad Gateway</html>',
            0,
        )
        response.text = '<html>Bad Gateway</html>'
        with (
            patch(REQUEST, return_value=response),
            self.assertRaises(ApiException) as contexto,
        ):
            self.client.get('dte/contribuyentes/info/1')
        self.assertEqual(contexto.exception.code, 502)
        self.assertEqual(
            contexto.exception.message,
            'Error al decodificar los datos en JSON: '
            '<html>Bad Gateway</html>',
        )


if __name__ == '__main__':
    unittest.main(verbosity=2)
