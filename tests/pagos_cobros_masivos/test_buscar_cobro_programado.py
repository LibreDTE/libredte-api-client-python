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

"""Tests of the information of the charge of a temporary DTE."""

from tests.pagos_cobros_masivos.abstract_pagos_cobros_masivos import (
    AbstractPagosCobrosMasivos,
)
from tests.respuestas import leer_cobro


class TestBuscarCobroProgramado(AbstractPagosCobrosMasivos):

    """Test class to get the information of a charge."""

    def test_buscar_cobro(self) -> None:
        """The charge information of a temporary DTE is that of its charge."""
        rut = self.contribuyente_rut
        cobro = leer_cobro(self._buscar_cobro_dte_temp(rut))
        informacion = leer_cobro(
            self.cobros.get_cobro_info(cobro['codigo'], rut),
        )
        self.assertEqual(informacion['codigo'], cobro['codigo'])
        self._mostrar('cobro', informacion)
