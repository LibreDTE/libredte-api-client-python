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

"""Tests of the deletion of a temporary DTE."""

from http import HTTPStatus

from libredte.api_client import ApiException
from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_booleano


class TestEliminarDteTemp(AbstractDteFacturacion):

    """Test class to test the delete temporary DTE function."""

    def test_eliminar_dte_temp(self) -> None:
        """After deleting it, the temporary DTE no longer exists."""
        dte_temporal = self._emitir_dte_temporal(self.datos)
        identificacion = (
            dte_temporal['receptor'],
            dte_temporal['dte'],
            dte_temporal['codigo'],
            self.contribuyente_rut,
        )
        eliminado = leer_booleano(
            self.dte.delete_dte_temporal(*identificacion),
        )
        self.assertTrue(eliminado)
        with self.assertRaises(ApiException) as contexto:
            self.dte.get_dte_temporal(*identificacion)
        self.assertEqual(contexto.exception.code, HTTPStatus.NOT_FOUND)
        self._mostrar('dte_eliminado', eliminado)
