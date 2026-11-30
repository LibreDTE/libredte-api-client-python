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
Tests of the connection configuration of ApiClient, without network.

    python tests/run.py api_client.test_conexion
"""

import os
import socket
import threading
import time
import unittest
import warnings
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import ClassVar, override
from unittest.mock import Mock, patch

import requests

from libredte.api_client import ApiClient, ApiException
from libredte.api_client.dte import Dte

REQUEST = 'libredte.api_client.requests.Session.request'
HASH = '0' * 32
URL = 'https://libredte.invalid'


class TestConexion(unittest.TestCase):

    """Timeout, redirects and use of HTTPS."""

    def setUp(self) -> None:
        """Prepare a successful response, without environment variables."""
        entorno = patch.dict(os.environ, {}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        self.response = Mock(spec=requests.Response)
        self.response.status_code = 200

    def test_timeout_por_defecto(self) -> None:
        """Without a timeout, a network failure would hang the request."""
        with patch(REQUEST, return_value=self.response) as request:
            ApiClient(HASH, URL).get('dte/contribuyentes/info/1')
        self.assertEqual(request.call_args.kwargs['timeout'], (10, 300))

    def test_timeout_configurable(self) -> None:
        """The wrappers allow changing or disabling the timeout."""
        for timeout in (5, (3, 60), None):
            with (
                self.subTest(timeout=timeout),
                patch(REQUEST, return_value=self.response) as request,
            ):
                Dte(HASH, URL, api_timeout=timeout).get_xml_dte_real(33, 1, 2)
                self.assertEqual(request.call_args.kwargs['timeout'], timeout)

    def test_redireccion_es_error(self) -> None:
        """A redirect is not followed: a POST would lose its data."""
        location = 'https://libredte.cl/api/dte/documentos/emitir'
        self.response.status_code = 301
        self.response.headers = {'Location': location}
        with (
            patch(REQUEST, return_value=self.response) as request,
            self.assertRaises(ApiException) as contexto,
        ):
            ApiClient(HASH, URL).post('dte/documentos/emitir', {'dte': 33})
        self.assertIs(request.call_args.kwargs['allow_redirects'], False)
        self.assertEqual(contexto.exception.code, 301)
        self.assertIn(location, contexto.exception.message)

    def test_redireccion_sin_raise_for_status(self) -> None:
        """With raise_for_status=False the redirect is returned."""
        self.response.status_code = 302
        self.response.headers = {'Location': f'{URL}/otra'}
        with patch(REQUEST, return_value=self.response):
            response = ApiClient(HASH, URL, raise_for_status=False).get('x')
        self.assertIs(response, self.response)

    def test_aviso_si_la_url_no_usa_https(self) -> None:
        """With http:// the hash travels unencrypted: a warning is issued."""
        with self.assertWarns(UserWarning):
            ApiClient(HASH, 'http://libredte.cl')

    def test_sin_aviso_en_https_o_servidor_local(self) -> None:
        """HTTPS and local servers (development) do not produce a warning."""
        for url in (URL, 'http://localhost:8080', 'http://127.0.0.1'):
            with (
                self.subTest(url=url),
                warnings.catch_warnings(record=True) as avisos,
            ):
                warnings.simplefilter('always')
                ApiClient(HASH, url)
                self.assertEqual(avisos, [])



class _Servidor(BaseHTTPRequestHandler):

    """Local test HTTP server (it responds according to the path)."""

    # Cookie header received in each request
    cookies: ClassVar[list[str | None]] = []

    @override
    def log_request(
        self,
        code: int | str = '-',
        size: int | str = '-',
    ) -> None:
        """Do not show the log of the requests."""

    def do_GET(self) -> None:
        """Respond with JSON, after 1 second if the path is /api/lento."""
        _Servidor.cookies.append(self.headers.get('Cookie'))
        if self.path.startswith('/api/lento'):
            time.sleep(1)
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Set-Cookie', 'PHPSESSID=abc; Path=/')
        self.end_headers()
        self.wfile.write(b'{}')


class TestSesionReal(unittest.TestCase):

    """Real HTTP session against local servers (127.0.0.1)."""

    def setUp(self) -> None:
        """Start a local HTTP server, without environment variables."""
        entorno = patch.dict(os.environ, {}, clear=True)
        entorno.start()
        self.addCleanup(entorno.stop)
        _Servidor.cookies = []
        servidor = ThreadingHTTPServer(('127.0.0.1', 0), _Servidor)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        self.url = f'http://127.0.0.1:{servidor.server_address[1]}'

    def test_timeout_de_lectura(self) -> None:
        """A server that does not respond in time is a timeout error."""
        client = ApiClient(HASH, self.url, timeout=(1, 0.2))
        with self.assertRaises(ApiException) as contexto:
            client.get('lento')
        self.assertTrue(
            contexto.exception.message.startswith('Error de timeout:'),
            contexto.exception.message,
        )

    def test_no_envia_cookies(self) -> None:
        """Each request is independent: cookies are not sent again."""
        client = ApiClient(HASH, self.url)
        client.get('uno')
        client.get('dos')
        self.assertEqual(_Servidor.cookies, [None, None])

    def test_no_repite_una_solicitud_que_llego(self) -> None:
        """A request that arrived and was cut is not retried (it may issue)."""
        conexiones: list[int] = []
        escucha = socket.socket()
        escucha.bind(('127.0.0.1', 0))
        escucha.listen()
        self.addCleanup(escucha.close)

        def cortar() -> None:
            """Accept the connections and close them without responding."""
            while True:
                try:
                    conexion, _ = escucha.accept()
                except OSError:
                    return
                conexiones.append(1)
                conexion.recv(1024)
                conexion.close()

        threading.Thread(target=cortar, daemon=True).start()
        url = f'http://127.0.0.1:{escucha.getsockname()[1]}'
        with self.assertRaises(ApiException):
            ApiClient(HASH, url).post('dte/documentos/emitir', {'dte': 33})
        self.assertEqual(len(conexiones), 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
