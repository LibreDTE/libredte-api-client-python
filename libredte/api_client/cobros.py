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

"""Wrapper for the charge resources of the LibreDTE API."""

from collections.abc import Mapping

import requests

from . import ApiBase


class Cobros(ApiBase):

    """
    Class to interact with the charge endpoints of the API.

    Provides methods for charge-related operations, such as getting
    information about specific charges and paying charges.
    """

    def get_cobros(
        self,
        emisor: str | int,
        filtros: Mapping[str, object],
    ) -> requests.Response:
        """
        Get the information of several charges.

        Makes a POST request to look up information about multiple charges
        given the issuer's identifier and the charge filters.

        :param str emisor: Identifier of the issuer of the charges.
        :param dict filtros: Charge filtering data.
        :return: JSON response with the charge information.
        """
        url = self._ruta('/pagos/cobros/buscar', emisor)
        return self.client.post(url, data=filtros)

    def pagar_cobro(
        self,
        codigo: str,
        emisor: str | int,
        pagar_cobro: Mapping[str, object],
    ) -> requests.Response:
        """
        Pay a charge.

        Sends a POST request to pay a specific charge, identified by its
        code and the issuer, using the data provided for the payment.

        :param str codigo: Code that identifies the charge to pay.
        :param str emisor: Identifier of the issuer of the charge.
        :param dict pagar_cobro: Data of the payment to make.
        :return: JSON response with the result of the charge payment.
        """
        url = self._ruta('/pagos/cobros/pagar', codigo, emisor)
        return self.client.post(url, data=pagar_cobro)

    def get_cobro_dte_temporal(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
    ) -> requests.Response:
        """
        Get the charge information associated with a temporary DTE.

        Makes a GET request to look up charge information based on a
        temporary DTE, given the recipient's RUT, the DTE type, the code of
        the temporary DTE and the issuer's RUT.

        :param str receptor: RUT of the recipient associated with the
            temporary DTE.
        :param str dte: Type of the temporary DTE.
        :param str codigo: Unique code of the temporary DTE.
        :param str emisor: RUT of the issuer of the temporary DTE.
        :return: JSON response with the charge information of the temporary
            DTE.
        """
        url = self._ruta('/dte/dte_tmps/cobro', receptor, dte, codigo, emisor)
        return self.client.get(url)

    def get_cobro_dte_real(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
    ) -> requests.Response:
        """
        Get the charge information associated with a specific real DTE.

        Sends a GET request to look up charge information based on a real
        (issued) DTE, given the DTE type, the DTE folio and the issuer's
        RUT.

        :param str dte: Type of the real DTE.
        :param str folio: Folio of the real DTE.
        :param str emisor: RUT of the issuer of the real DTE.
        :return: JSON response with the charge information of the real DTE.
        """
        url = self._ruta('/dte/dte_emitidos/cobro', dte, folio, emisor)
        return self.client.get(url)

    def get_cobro_info(
        self,
        codigo: str,
        emisor: str | int,
    ) -> requests.Response:
        """
        Get detailed information about a specific charge.

        Makes a GET request to retrieve full details about a charge,
        identified by its code and the issuer's RUT. This information may
        include details such as the charge status, amounts and relevant
        dates, among other data specific to the queried charge.

        :param str codigo: Unique code that identifies the charge.
        :param str emisor: RUT of the issuer associated with the charge.
        :return: JSON response with the detailed information of the charge.
        """
        url = self._ruta('/pagos/cobros/info', codigo, emisor)
        return self.client.get(url)
