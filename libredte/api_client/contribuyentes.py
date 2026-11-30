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

"""Wrapper for the taxpayer resources of the LibreDTE API."""

import requests

from . import ApiBase


class Contribuyentes(ApiBase):

    """
    Class to interact with the taxpayer endpoints of the API.

    Provides methods to get information about specific taxpayers, based on
    their RUT.
    """

    def get_contribuyente(self, rut: str | int) -> requests.Response:
        """
        Get the information of a specific taxpayer.

        Makes a GET request to look up information about a taxpayer given
        their RUT. This information may include data such as the taxpayer's
        name, address and other relevant details.

        :param str rut: RUT of the taxpayer to look up.
        :return: JSON response with the taxpayer's information.
        """
        url = self._ruta('/dte/contribuyentes/info', rut)
        return self.client.get(url)
