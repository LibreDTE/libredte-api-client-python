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

"""Tests of the payment of charges of temporary DTE."""

from datetime import datetime

from tests.pagos_cobros_masivos.abstract_pagos_cobros_masivos import (
    AbstractPagosCobrosMasivos,
)
from tests.respuestas import leer_cobro, leer_objeto


class TestPagarCobroDteTemp(AbstractPagosCobrosMasivos):

    """Test class to pay charges of temporary DTE."""

    def test_pagar_cobro_dte_temp(self) -> None:
        """
        The paid charge keeps the date of the payment.

        IMPORTANT: The charge is left paid in the account of the taxpayer.
        """
        cobro = leer_cobro(self._buscar_cobro_dte_temp(self.contribuyente_rut))
        pago = {
            'medio': 'efectivo',
            'fecha': datetime.now().astimezone().strftime('%Y-%m-%d'),
        }
        pagado = leer_objeto(
            self.cobros.pagar_cobro(
                cobro['codigo'],
                self.contribuyente_rut,
                pago,
            ),
        )
        self.assertEqual(pagado['codigo'], cobro['codigo'])
        self.assertEqual(pagado['pagado'], pago['fecha'])
        self._mostrar('cobro', pagado)
