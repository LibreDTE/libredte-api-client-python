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

"""Wrapper for the system resources of the LibreDTE API."""

import requests

from . import ApiBase


class Moneda(ApiBase):

    """
    Class to interact with the currency endpoints of the API.

    Provides methods for currency-related operations, such as getting
    currency exchange rates for specific dates.
    """

    def get_moneda_cambios(
        self,
        to: str,
        day: str | None = None,
    ) -> requests.Response:
        """
        Get the exchange rate from USD to another currency on a date.

        This method makes a GET request to get the exchange rate from USD
        to the currency specified by the user on a given date. It is useful
        for historical or current currency conversion queries.

        :param str to: Code of the target currency to which USD is to be
            converted.
        :param str day: Date of the exchange rate query (YYYY-MM-DD). If
            None, the API uses today's date.
        :return: JSON response with the exchange rate from USD to the
            specified currency on the given date.
        """
        recurso = '/sistema/general/moneda_cambios/tasa/USD'
        if day is None:
            url = self._ruta(recurso, to)
        else:
            url = self._ruta(recurso, to, day)
        return self.client.get(url)
