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

"""Tests of the update of the status of a real DTE."""

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_objeto


class TestActualizarEstadoDteReal(AbstractDteFacturacion):

    """Test class to update the status of an issued (real) DTE."""

    def test_actualizar_estado_dte_real(self) -> None:
        """
        The update returns the review status of the DTE in the SII.

        IMPORTANT: The DTE must have been sent to the SII (have a Track ID).
        """
        documento = self._primer_dte_emitido()
        estado = leer_objeto(
            self.dte.dte_emitidos_actualizar_estado(
                documento['dte'],
                documento['folio'],
                self.contribuyente_rut,
                filtros={'usarWebservice': 1},
            ),
        )
        self.assertIn('revision_estado', estado)
        self._mostrar('estado', estado)
