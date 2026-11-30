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

"""Data of the DTE issued by the tests."""

from datetime import datetime
from os import getenv


def datos_dte_temporal(rut_emisor: str) -> dict[str, object]:
    """
    Build the data of a test invoice (DTE 33) for the SII.

    The issue date is today, or the one of the environment variable
    TEST_DTE_FACTURAR_FECHA_EMISION.

    :param str rut_emisor: RUT of the issuer, with check digit.
    :return: Data of the DTE to issue it as a temporary DTE.
    """
    fecha_emision = getenv(
        'TEST_DTE_FACTURAR_FECHA_EMISION',
        datetime.now().astimezone().strftime('%Y-%m-%d'),
    ).strip()
    return {
        'Encabezado': {
            'IdDoc': {
                'TipoDTE': 33,
                'FchEmis': fecha_emision,
            },
            'Emisor': {
                'RUTEmisor': rut_emisor,
            },
            'Receptor': {
                'RUTRecep': '60803000-K',
                'RznSocRecep': 'Servicio de Impuestos Internos (SII)',
                'GiroRecep': 'Administración Pública',
                'Contacto': '+56 2 3252 5575',
                'CorreoRecep': 'facturacionmipyme@sii.cl',
                'DirRecep': 'Teatinos 120',
                'CmnaRecep': 'Santiago',
            },
        },
        'Detalle': [
            {
                # For exempt items add IndExe with value 1.
                'NmbItem': 'Asesoría de LibreDTE',
                'QtyItem': 1,
                'PrcItem': 1000,
            },
        ],
        'Referencia': [
            {
                'TpoDocRef': 801,
                'FolioRef': 'OC123',
                'FchRef': '2015-10-01',
            },
        ],
    }
