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

"""Base class of the bulk payments and charges tests."""

import unittest
from datetime import datetime, timedelta
from typing import ClassVar

import requests

from libredte.api_client import ApiClient, ApiException
from libredte.api_client.cobros import Cobros
from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)


class AbstractPagosCobrosMasivos(AbstractDteFacturacion):

    """
    Inheritable class for bulk payments and charges.

    It inherits the preparation of the DTE client and the issuing of
    temporary DTE (which are deleted when each test ends, along with their
    charge if it is not paid).
    """

    cobros: ClassVar[Cobros]

    @classmethod
    def setUpClass(cls) -> None:
        """Prepare the API clients of DTE and of charges."""
        super().setUpClass()
        try:
            cls.cobros = Cobros()
            cls.cobros.client.set_contribuyente(cls.contribuyente_rut)
            cls.cobros.client.set_ambiente_sii(ApiClient.AMBIENTE_SII_PRUEBAS)
        except ApiException as e:
            msg = f'Configuración inválida para las pruebas: {e}'
            raise unittest.SkipTest(msg) from e

    def _buscar_cobro_dte_temp(self, rut: str) -> requests.Response:
        """
        Search the charge of a temporary DTE issued for the test.

        :param str rut: RUT of the issuer associated with the charge.
        :return: JSON response with the charge of the temporary DTE.
        """
        dte_temporal = self._emitir_dte_temporal(self.datos)
        return self.cobros.get_cobro_dte_temporal(
            dte_temporal['receptor'],
            dte_temporal['dte'],
            dte_temporal['codigo'],
            rut,
        )

    def _listar_cobros(self, rut: str) -> requests.Response:
        """
        Inheritable method to list charges.

        :param str rut: RUT of the issuer of the charge.
        :return: JSON response with the list of charges.
        """
        hoy = datetime.now().astimezone()
        filtros = {
            'fecha_desde': (hoy - timedelta(days=30)).strftime('%Y-%m-%d'),
            'fecha_hasta': hoy.strftime('%Y-%m-%d'),
            'pagado': False,
        }
        return self.cobros.get_cobros(rut, filtros)
