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

"""Wrapper for the DTE resources of the LibreDTE API."""

from collections.abc import Mapping

import requests

from . import ApiBase


class Dte(ApiBase):

    """
    Class to interact with the DTE endpoints of the API.

    This class inherits from ApiBase and provides specific methods for
    DTE-related operations: issuing and generating DTEs, both temporary and
    real, searching for them, downloading their PDF and XML, and sending them
    by email.
    """

    def emitir_dte_temporal(
        self,
        dte_temporal: Mapping[str, object],
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Issue a temporary DTE.

        :param dict dte_temporal: Data of the temporary DTE to issue.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: JSON response with the issued temporary DTE.
        """
        query = self._query(filtros)
        url = f'/dte/documentos/emitir?{query}'
        return self.client.post(url, data=dte_temporal)

    def get_dte_temporal(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get information about a specific temporary DTE.

        :param str receptor: RUT of the recipient.
        :param str dte: DTE type.
        :param str codigo: Code of the temporary DTE.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: JSON response with the information of the temporary DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta('/dte/dte_tmps/info', receptor, dte, codigo, emisor)
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def delete_dte_temporal(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
    ) -> requests.Response:
        """
        Delete a specific temporary DTE.

        :param str receptor: RUT of the recipient.
        :param str dte: DTE type.
        :param str codigo: Code of the temporary DTE.
        :param str emisor: RUT of the issuer.
        :return: JSON response with a boolean that is true if the temporary
            DTE was deleted.
        """
        url = self._ruta(
            '/dte/dte_tmps/eliminar',
            receptor,
            dte,
            codigo,
            emisor,
        )
        return self.client.get(url)

    def emitir_dte_real(
        self,
        dte_real: Mapping[str, object],
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Generate a real DTE from the data of a temporary DTE.

        :param dict dte_real: Data of the real DTE to generate.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: JSON response with the generated real DTE.
        """
        query = self._query(filtros)
        url = f'/dte/documentos/generar?{query}'
        return self.client.post(url, data=dte_real)

    def get_dte_real(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get information about a specific real DTE.

        :param str dte: DTE type.
        :param str folio: DTE folio.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: JSON response with the information of the real DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta('/dte/dte_emitidos/info', dte, folio, emisor)
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def dte_temporal_enviar_email(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
        data_email: Mapping[str, object],
    ) -> requests.Response:
        """
        Send a temporary DTE by email.

        :param str receptor: RUT of the recipient.
        :param str dte: DTE type.
        :param str codigo: Code of the temporary DTE.
        :param str emisor: RUT of the issuer.
        :param dict data_email: Data of the email to send.
        :return: JSON response with the result of the sending.
        """
        url = self._ruta(
            '/dte/dte_tmps/enviar_email',
            receptor,
            dte,
            codigo,
            emisor,
        )
        return self.client.post(url, data=data_email)

    def dte_real_enviar_email(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
        data_email: Mapping[str, object],
    ) -> requests.Response:
        """
        Send a real DTE by email.

        :param str dte: DTE type.
        :param str folio: DTE folio.
        :param str emisor: RUT of the issuer.
        :param dict data_email: Data of the email to send.
        :return: JSON response with the result of the sending.
        """
        url = self._ruta('/dte/dte_emitidos/enviar_email', dte, folio, emisor)
        return self.client.post(url, data=data_email)

    def get_pdf_dte_real(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get the PDF of a specific real DTE.

        :param str dte: DTE type.
        :param str folio: DTE folio.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: Response with the PDF of the real DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta('/dte/dte_emitidos/pdf', dte, folio, emisor)
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def get_dte_emitidos(
        self,
        emisor: str | int,
        filtros: Mapping[str, object],
    ) -> requests.Response:
        """
        Search the DTEs issued by an issuer using search filters.

        :param str emisor: RUT of the issuer.
        :param dict filtros: Search filters to apply.
        :return: JSON response with the issued DTEs that match the
            filters.
        """
        url = self._ruta('/dte/dte_emitidos/buscar', emisor)
        return self.client.post(url, data=filtros)

    def dte_emitidos_actualizar_estado(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Update the status of an issued DTE.

        :param str dte: DTE type.
        :param str folio: DTE folio.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the status update
            (optional).
        :return: JSON response with the result of the DTE status
            update.
        """
        query = self._query(filtros)
        ruta = self._ruta(
            '/dte/dte_emitidos/actualizar_estado',
            dte,
            folio,
            emisor,
        )
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def dte_emitidos_consultar(
        self,
        filtros: Mapping[str, object],
    ) -> requests.Response:
        """
        Query the issued DTEs using search filters.

        :param dict filtros: Search filters to apply in the query.
        :return: JSON response with the issued DTEs that match the
            filters.
        """
        return self.client.post('/dte/dte_emitidos/consultar', data=filtros)

    def dte_emitidos_ted(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get the TED (DTE electronic stamp) of an issued DTE.

        :param str dte: DTE type.
        :param str folio: DTE folio.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: Response with the TED of the requested DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta('/dte/dte_emitidos/ted', dte, folio, emisor)
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def get_dte_temporales(
        self,
        emisor: str | int,
        filtros: Mapping[str, object],
    ) -> requests.Response:
        """
        Get a list of temporary DTEs.

        :param str emisor: RUT of the issuer.
        :param dict filtros: Search filters to apply.
        :return: JSON response with the list of temporary DTEs.
        """
        url = self._ruta('/dte/dte_tmps/buscar', emisor)
        return self.client.post(url, data=filtros)

    def get_dte_recibidos(
        self,
        receptor: str | int,
        filtros: Mapping[str, object],
    ) -> requests.Response:
        """
        Get a list of received DTEs.

        :param str receptor: RUT of the recipient.
        :param dict filtros: Search filters to apply.
        :return: JSON response with the list of received DTEs.
        """
        url = self._ruta('/dte/dte_recibidos/buscar', receptor)
        return self.client.post(url, data=filtros)

    def get_pdf_dte_temporal(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get the PDF of a specific temporary DTE.

        :param str receptor: RUT of the recipient.
        :param str dte: DTE type.
        :param str codigo: DTE code.
        :param str emisor: RUT of the issuer.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: Response with the PDF of the temporary DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta('/dte/dte_tmps/pdf', receptor, dte, codigo, emisor)
        url = f'{ruta}?{query}'
        return self.client.get(url)

    def get_xml_dte_temporal(
        self,
        receptor: str | int,
        dte: str | int,
        codigo: str,
        emisor: str | int,
    ) -> requests.Response:
        """
        Get the XML of a temporary DTE.

        :param str receptor: RUT of the recipient.
        :param str dte: DTE type.
        :param str codigo: Code of the temporary DTE.
        :param str emisor: RUT of the issuer.
        :return: Base64-encoded response with the XML of the temporary DTE.
        """
        url = self._ruta('/dte/dte_tmps/xml', receptor, dte, codigo, emisor)
        return self.client.get(url)

    def get_xml_dte_real(
        self,
        dte: str | int,
        folio: str | int,
        emisor: str | int,
    ) -> requests.Response:
        """
        Get the XML of an issued DTE.

        :param str dte: DTE type.
        :param str folio: Folio of the issued DTE.
        :param str emisor: RUT of the issuer.
        :return: Base64-encoded response with the XML of the issued DTE.
        """
        url = self._ruta('/dte/dte_emitidos/xml', dte, folio, emisor)
        return self.client.get(url)

    def get_xml_dte_recibido(
        self,
        emisor: str | int,
        dte: str | int,
        folio: str | int,
        receptor: str | int,
    ) -> requests.Response:
        """
        Get the XML of a received DTE.

        :param str emisor: RUT of the issuer.
        :param str dte: DTE type.
        :param str folio: Folio of the received DTE.
        :param str receptor: RUT of the recipient.
        :return: Base64-encoded response with the XML of the received DTE.
        """
        url = self._ruta(
            '/dte/dte_recibidos/xml',
            emisor,
            dte,
            folio,
            receptor,
        )
        return self.client.get(url)

    def get_dte_recibido(
        self,
        emisor: str | int,
        dte: str | int,
        folio: str | int,
        receptor: str | int,
        filtros: Mapping[str, object] | None = None,
    ) -> requests.Response:
        """
        Get information about a specific received DTE.

        :param str emisor: RUT of the issuer.
        :param str dte: DTE type.
        :param str folio: Folio of the received DTE.
        :param str receptor: RUT of the recipient.
        :param dict filtros: Additional parameters for the query
            (optional).
        :return: JSON response with the information of the received DTE.
        """
        query = self._query(filtros)
        ruta = self._ruta(
            '/dte/dte_recibidos/info',
            emisor,
            dte,
            folio,
            receptor,
        )
        url = f'{ruta}?{query}'
        return self.client.get(url)
