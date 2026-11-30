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

"""Base class of the DTE invoicing tests."""

import json
import unittest
from collections.abc import Mapping
from datetime import datetime, timedelta
from http import HTTPStatus
from os import getenv
from typing import ClassVar

import requests

from libredte.api_client import ApiClient, ApiException
from libredte.api_client.dte import Dte
from tests.datos import datos_dte_temporal
from tests.respuestas import (
    DteEmitido,
    DteRecibido,
    DteTemporal,
    leer_dte_temporal,
    leer_dtes_emitidos,
    leer_dtes_recibidos,
)


class AbstractDteFacturacion(unittest.TestCase):

    """
    Inheritable class to handle DTE invoicing.

    The tests use the real API with the taxpayer of LIBREDTE_RUT, in the SII
    test environment. The temporary DTE they issue are deleted when each
    test ends.
    """

    # Assigned when each test class is prepared (setUpClass).
    dte: ClassVar[Dte]
    verbose: ClassVar[bool]
    contribuyente_rut: ClassVar[str]
    # Filters for the listings: documents of the last 30 days.
    filtros: ClassVar[dict[str, str]]
    # Data of the DTE issued by the tests.
    datos: ClassVar[dict[str, object]]

    @classmethod
    def setUpClass(cls) -> None:
        """Prepare the API client for the test taxpayer."""
        verbose = getenv('TEST_VERBOSE', '').strip().lower()
        cls.verbose = verbose in ('1', 'true', 'si', 'sí', 'yes')
        cls.contribuyente_rut = getenv('LIBREDTE_RUT', '').strip()
        # Without the environment variables (or with invalid values) the
        # tests are skipped, instead of crashing.
        faltan = [
            nombre
            for nombre in ('LIBREDTE_HASH', 'LIBREDTE_RUT')
            if not getenv(nombre, '').strip()
        ]
        if faltan:
            msg = f'Faltan las variables de entorno: {", ".join(faltan)}.'
            raise unittest.SkipTest(msg)
        try:
            # One client per test class: the configuration of a class does
            # not affect the others.
            cls.dte = Dte()
            cls.dte.client.set_contribuyente(cls.contribuyente_rut)
            cls.dte.client.set_ambiente_sii(ApiClient.AMBIENTE_SII_PRUEBAS)
        except ApiException as e:
            msg = f'Configuración inválida para las pruebas: {e}'
            raise unittest.SkipTest(msg) from e
        hoy = datetime.now().astimezone()
        cls.filtros = {
            'fecha_desde': (hoy - timedelta(days=30)).strftime('%Y-%m-%d'),
            'fecha_hasta': hoy.strftime('%Y-%m-%d'),
        }
        cls.datos = datos_dte_temporal(cls.contribuyente_rut)

    def _mostrar(self, etiqueta: str, valor: object) -> None:
        """
        Show a result on screen, if TEST_VERBOSE is enabled.

        :param str etiqueta: Description of the result.
        :param object valor: Result (text, or data that is shown as JSON).
        """
        if self.verbose:
            texto = valor if isinstance(valor, str) else json.dumps(valor)
            print(f'{self.id()} {etiqueta}:', texto)

    def _listar_dtes_temp(self, rut: str) -> requests.Response:
        """
        Inheritable method to search and list temporary DTE.

        :param str rut: RUT of the issuer associated with the temporary DTE.
        :return: JSON response with the list of temporary DTE.
        """
        return self.dte.get_dte_temporales(rut, self.filtros)

    def _listar_dtes_reales(self, rut: str) -> requests.Response:
        """
        Inheritable method to search and list real DTE.

        :param str rut: RUT of the issuer associated with the real DTE.
        :return: JSON response with the list of real DTE.
        """
        return self.dte.get_dte_emitidos(rut, self.filtros)

    def _listar_dtes_recibidos(self, rut: str) -> requests.Response:
        """
        Inheritable method to search and list received DTE.

        :param str rut: RUT of the receiver (taxpayer) of the received DTE.
        :return: JSON response with the list of received DTE.
        """
        return self.dte.get_dte_recibidos(rut, self.filtros)

    def _emitir_dte_temporal(
        self,
        datos: Mapping[str, object],
    ) -> DteTemporal:
        """
        Issue a temporary DTE, which is deleted when the test ends.

        :param dict datos: Data of the temporary DTE to issue.
        :return: Issued temporary DTE.
        """
        dte_temporal = leer_dte_temporal(self.dte.emitir_dte_temporal(datos))
        self.addCleanup(self._eliminar_dte_temporal, dte_temporal)
        return dte_temporal

    def _eliminar_dte_temporal(self, dte_temporal: DteTemporal) -> None:
        """
        Delete a temporary DTE issued by the test, if it still exists.

        If it no longer exists (the test deleted it or generated the real DTE
        with it), the API responds 404 and there is nothing to delete.

        :param dict dte_temporal: Temporary DTE to delete.
        """
        try:
            self.dte.delete_dte_temporal(
                dte_temporal['receptor'],
                dte_temporal['dte'],
                dte_temporal['codigo'],
                dte_temporal['emisor'],
            )
        except ApiException as e:
            if e.code != HTTPStatus.NOT_FOUND:
                raise

    def _primer_dte_emitido(self) -> DteEmitido:
        """
        Get the most recent real DTE of the last 30 days.

        If there is none, the test is skipped: it depends on existing issued
        DTE.

        :return: Issued DTE.
        """
        try:
            documentos = leer_dtes_emitidos(
                self._listar_dtes_reales(self.contribuyente_rut),
            )
        except ApiException as e:
            # The API responds 404 if the search does not find documents.
            if e.code != HTTPStatus.NOT_FOUND:
                raise
            documentos = []
        if not documentos:
            self.skipTest('No hay DTE emitidos en los últimos 30 días.')
        return documentos[0]

    def _primer_dte_recibido(self) -> DteRecibido:
        """
        Get the most recent received DTE of the last 30 days.

        If there is none, the test is skipped: it depends on existing
        received DTE.

        :return: Received DTE.
        """
        documentos = leer_dtes_recibidos(
            self._listar_dtes_recibidos(self.contribuyente_rut),
        )
        if not documentos:
            self.skipTest('No hay DTE recibidos en los últimos 30 días.')
        return documentos[0]
