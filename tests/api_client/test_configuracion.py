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
Tests of the taxpayer and environment configuration, without network.

    python tests/run.py api_client.test_configuracion
"""

import os
import unittest
from unittest.mock import patch

from libredte.api_client import ApiClient, ApiException

HASH = '0' * 32
URL = 'https://libredte.invalid'


class TestConfiguracion(unittest.TestCase):

    """RUT of the taxpayer and SII environment."""

    def setUp(self) -> None:
        """Prepare a client with LIBREDTE_RUT set in the environment."""
        entorno = patch.dict(
            os.environ,
            {'LIBREDTE_RUT': '76192083-9'},
            clear=True,
        )
        entorno.start()
        self.addCleanup(entorno.stop)
        self.client = ApiClient(HASH, URL)

    def test_contribuyente_desde_el_entorno(self) -> None:
        """Without a RUT, LIBREDTE_RUT is used, without the check digit."""
        self.assertEqual(self.client.rut, 76192083)
        self.assertEqual(self.client.set_contribuyente(None), 76192083)

    def test_contribuyente_vacio_lo_quita(self) -> None:
        """With '' the taxpayer is removed, even if LIBREDTE_RUT is set."""
        self.assertIsNone(self.client.set_contribuyente(''))
        self.assertIsNone(self.client.rut)

    def test_contribuyente_invalido(self) -> None:
        """An invalid RUT is an error and keeps the configured taxpayer."""
        invalidos: tuple[int | str, ...] = (
            'abc',
            True,
            False,
            0,
            -76192083,
            '-76192083',
            '76192083-',
            '1-2-3',
            '76192083-X',
            '76192083-10',
        )
        for rut in invalidos:
            with self.subTest(rut=rut), self.assertRaises(ApiException):
                self.client.set_contribuyente(rut)
            self.assertEqual(self.client.rut, 76192083)

    def test_contribuyente_formatos_validos(self) -> None:
        """Accept the RUT with or without dots and check digit (0-9 or K)."""
        validos: tuple[int | str, ...] = (
            76192083,
            '76192083',
            ' 76192083 ',
            '76.192.083',
            '76192083-9',
            '76.192.083-9',
            '76192083-k',
            '76192083-K',
        )
        for rut in validos:
            with self.subTest(rut=rut):
                self.assertEqual(self.client.set_contribuyente(rut), 76192083)

    def test_ambiente_sin_distinguir_mayusculas(self) -> None:
        """'Produccion' or ' TEST ' are valid, as in lowercase."""
        casos = {
            'Produccion': ApiClient.AMBIENTE_SII_PRODUCCION,
            'PALENA': ApiClient.AMBIENTE_SII_PRODUCCION,
            ' TEST ': ApiClient.AMBIENTE_SII_PRUEBAS,
            'Maullin': ApiClient.AMBIENTE_SII_PRUEBAS,
        }
        for ambiente, esperado in casos.items():
            with self.subTest(ambiente=ambiente):
                self.assertEqual(
                    self.client.set_ambiente_sii(ambiente),
                    esperado,
                )

    def test_ambiente_invalido(self) -> None:
        """An unknown environment is an error."""
        with self.assertRaises(ApiException):
            self.client.set_ambiente_sii('desarrollo')


if __name__ == '__main__':
    unittest.main(verbosity=2)
