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

"""Tests of sending a real DTE by email."""

import unittest
from os import getenv
from typing import ClassVar

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)


class TestEnviarEmailDteReal(AbstractDteFacturacion):

    """Test class to send an issued (real) DTE by email."""

    # Email the DTE is sent to (environment variable TEST_EMAIL).
    email: ClassVar[str]

    @classmethod
    def setUpClass(cls) -> None:
        """Prepare the client and the destination email of the test."""
        email = getenv('TEST_EMAIL', '').strip()
        if not email:
            msg = 'Se debe configurar la variable de entorno TEST_EMAIL.'
            raise unittest.SkipTest(msg)
        cls.email = email
        super().setUpClass()

    def test_enviar_email_dte_real(self) -> None:
        """
        The issued DTE is sent by email to TEST_EMAIL.

        IMPORTANT: If the receiver of the DTE has no email, the API saves
        TEST_EMAIL as the email of the receiver.
        """
        documento = self._primer_dte_emitido()
        dte = documento['dte']
        folio = documento['folio']
        rut = self.contribuyente_rut
        datos_email = {
            'emails': [self.email],
            'asunto': (
                '[LibreDTE API Client Test] Envío de DTE '
                f'T{dte}F{folio} de {rut}'
            ),
            'mensaje': (
                'LibreDTE API Client Test: DTE ID '
                f'T{dte}F{folio} de {rut}.'
            ),
            'pdf': True,
            'cedible': True,
            'papelContinuo': False,
        }
        response = self.dte.dte_real_enviar_email(dte, folio, rut, datos_email)
        self.assertEqual(response.status_code, 200)
        self._mostrar('email', response.text)
