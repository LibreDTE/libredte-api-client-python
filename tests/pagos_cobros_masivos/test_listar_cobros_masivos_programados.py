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

"""Tests of the list of charges."""

from tests.pagos_cobros_masivos.abstract_pagos_cobros_masivos import (
    AbstractPagosCobrosMasivos,
)
from tests.respuestas import leer_lista_objetos


class TestListarCobrosMasivosProgramados(AbstractPagosCobrosMasivos):

    """Test class to list charges."""

    def test_listar_cobros(self) -> None:
        """The list of unpaid charges does not include paid charges."""
        response = self._listar_cobros(self.contribuyente_rut)
        cobros = leer_lista_objetos(response)
        for cobro in cobros:
            self.assertFalse(cobro.get('pagado'), cobro)
        self._mostrar('cobros', cobros)
