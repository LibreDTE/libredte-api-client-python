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

"""Tests of getting the TED of a real DTE."""

from base64 import b64decode
from xml.etree import ElementTree

from tests.dte_facturacion.abstract_dte_facturacion import (
    AbstractDteFacturacion,
)
from tests.respuestas import leer_texto


class TestObtenerTedDteReal(AbstractDteFacturacion):

    """Test class to get the TED of an issued document."""

    def _leer_xml(self, contenido: bytes) -> ElementTree.Element:
        """
        Read an SII XML (encoded in ISO-8859-1).

        :param bytes contenido: XML.
        :return: Root element of the XML.
        """
        parser = ElementTree.XMLParser(encoding='ISO-8859-1')
        return ElementTree.fromstring(contenido, parser=parser)

    def test_dte_ted(self) -> None:
        """The TED in XML format (in base64) is an XML with a TED root."""
        documento = self._primer_dte_emitido()
        response = self.dte.dte_emitidos_ted(
            documento['dte'],
            documento['folio'],
            self.contribuyente_rut,
            # Options: png (default), bmp, xml
            filtros={'formato': 'xml'},
        )
        ted = b64decode(leer_texto(response), validate=True)
        self.assertTrue(self._leer_xml(ted).tag.endswith('TED'))
        self._mostrar('ted', ted.decode('ISO-8859-1'))
