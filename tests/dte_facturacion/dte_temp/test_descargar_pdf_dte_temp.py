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

"""Tests of the download of the PDF of a temporary DTE."""

import os

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)


class TestDescargarPdfDteTemp(AbstractDteFacturacion):

    """Test class to download a PDF of a temporary DTE."""

    def _guardar(self, carpeta: str, nombre: str, contenido: bytes) -> str:
        """
        Save a downloaded file in tests/archivos/dte_facturacion.

        :param str carpeta: Subfolder of the file.
        :param str nombre: Name of the file.
        :param bytes contenido: Content of the file.
        :return: Path of the saved file.
        """
        tests_dir = os.path.dirname(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        )
        output_dir = os.path.join(
            tests_dir,
            'archivos',
            'dte_facturacion',
            carpeta,
        )
        os.makedirs(output_dir, exist_ok=True)
        filename = os.path.join(output_dir, nombre)
        with open(filename, 'wb') as f:
            f.write(contenido)
        return filename

    def test_descargar_pdf_dte_temp(self) -> None:
        """The PDF of the temporary DTE is a PDF file."""
        dte_temporal = self._emitir_dte_temporal(self.datos)
        response = self.dte.get_pdf_dte_temporal(
            dte_temporal['receptor'],
            dte_temporal['dte'],
            dte_temporal['codigo'],
            dte_temporal['emisor'],
        )
        self.assertTrue(response.content.startswith(b'%PDF'))
        # LIBREDTE_[rut_emisor]_[dte]_[codigo].pdf
        filename = self._guardar(
            'dte_temp_pdf',
            f'LIBREDTE_{self.contribuyente_rut}_{dte_temporal['dte']}_'
            f'{dte_temporal['codigo']}.pdf',
            response.content,
        )
        self._mostrar('filename', filename)
