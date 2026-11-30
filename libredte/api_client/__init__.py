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

"""
LibreDTE API client.

Includes the HTTP client (:class:`ApiClient`), the API exception
(:class:`ApiException`) and the base class of the wrappers (:class:`ApiBase`).
"""

import base64
import json
import warnings
from collections.abc import Mapping, Sequence
from http import HTTPStatus
from http.cookiejar import DefaultCookiePolicy
from os import getenv
from typing import Literal, TypeIs
from urllib.parse import (
    parse_qs,
    quote,
    urlencode,
    urljoin,
    urlparse,
    urlunparse,
)

import requests
from requests.adapters import HTTPAdapter
from requests.auth import HTTPBasicAuth
from urllib3.util import Retry


class ApiClient:

    """
    API client to integrate with LibreDTE.

    This class provides functionality to interact with the LibreDTE web
    services, allowing GET and POST operations and creating links to
    LibreDTE resources.

    :ivar str url: Base URL of the LibreDTE service.
    :ivar requests.auth.HTTPBasicAuth http_auth: Authentication for the HTTP
        requests.
    :ivar bool ssl_check: Whether the SSL certificate of the host must be
        verified.
    :ivar int rut: RUT of the taxpayer in LibreDTE, or None if it was not
        set.
    :ivar int ambiente_sii: SII environment (production or testing), or None
        if it was not set.
    :ivar timeout: Maximum waiting time of the requests, in seconds.
    :ivar requests.Session session: HTTP session of the requests (it reuses
        the connections and retries if it cannot connect).
    """

    __DEFAULT_URL = 'https://libredte.cl'
    __DEFAULT_VERSION = 'v1'
    __HASH_LENGTH = 32
    # Local servers (development), where HTTP is accepted without warning
    __LOCAL_HOSTS = ('localhost', '127.0.0.1', '::1')

    # Default maximum waiting time, in seconds: to connect and to receive
    # the response (some operations are slow, such as the ones that query
    # the SII)
    DEFAULT_TIMEOUT: tuple[float, float] = (10, 300)

    # Retries if it cannot connect to the server (the request did not arrive)
    CONNECT_RETRIES = 3

    AMBIENTE_SII_PRODUCCION = 0
    AMBIENTE_SII_PRUEBAS = 1

    http_auth: HTTPBasicAuth
    ssl_check: bool
    rut: int | None
    ambiente_sii: int | None
    session: requests.Session

    def __init__(
        self,
        api_hash: str | None = None,
        url: str | None = None,
        version: str | None = None,
        raise_for_status: bool = True,
        timeout: float | tuple[float, float] | None = DEFAULT_TIMEOUT,
    ) -> None:
        """
        Initialize the API client with the configuration of the requests.

        :param str api_hash: Authentication hash of the user. If None, it is
            taken from the LIBREDTE_HASH environment variable.
        :param str url: Base URL of the LibreDTE service. If None, it is
            taken from the LIBREDTE_URL environment variable, or the default
            URL is used.
        :param str version: Version of the API to use. By default, a
            predefined version is used.
        :param bool raise_for_status: Whether to raise an exception
            automatically for HTTP error responses (and redirects). Default
            is True.
        :param timeout: Maximum waiting time of the requests, in seconds: a
            number, or a tuple (connect, read). Default is
            :attr:`DEFAULT_TIMEOUT`; None waits without limit.
        :type timeout: float, tuple, optional
        :raises ApiException: If the user's hash is invalid or missing.
        """
        self.set_hash(api_hash)
        self.url = self.__validate_url(url)
        self.headers = self.__generate_headers()
        self.version = version or self.__DEFAULT_VERSION
        self.raise_for_status = raise_for_status
        self.timeout = timeout
        self.session = self.__create_session()
        self.set_ssl()
        self.set_contribuyente()
        self.set_ambiente_sii()

    def __create_session(self) -> requests.Session:
        """
        Create the HTTP session used to make the requests to the API.

        The session reuses the connections to the server. If it cannot
        connect, it retries up to :attr:`CONNECT_RETRIES` times (waiting 0, 1
        and 2 seconds): this is safe for any request, since it did not reach
        the server. If the request arrived, it is not retried, because
        operations such as issuing or deleting must not be repeated.

        The session does not store cookies: each request is authenticated
        with the hash and does not depend on the previous ones.

        :return: Configured HTTP session.
        :rtype: requests.Session
        """
        session = requests.Session()
        session.cookies.set_policy(DefaultCookiePolicy(allowed_domains=[]))
        # read and other set to False: those errors are not retried and are
        # re-raised as they are (with 0, urllib3 would wrap them in
        # MaxRetryError and a read timeout would be reported as a connection
        # error)
        reintentos = Retry(
            total=self.CONNECT_RETRIES,
            connect=self.CONNECT_RETRIES,
            read=False,
            status=0,
            other=False,
            backoff_factor=0.5,
        )
        adapter = HTTPAdapter(max_retries=reintentos)
        session.mount('https://', adapter)
        session.mount('http://', adapter)
        return session

    def __validate_hash(self, api_hash: str | None) -> str:
        """
        Validate and return the authentication hash.

        :param str api_hash: Authentication hash to validate.
        :return: Validated hash.
        :rtype: str
        :raises ApiException: If the hash is invalid or missing.
        """
        valor = api_hash or getenv('LIBREDTE_HASH')
        if not valor:
            msg = 'Se debe configurar la variable de entorno: LIBREDTE_HASH.'
            raise ApiException(msg)
        valor = str(valor).strip()
        if len(valor) != self.__HASH_LENGTH:
            msg = (
                f'El hash del usuario debe ser de {self.__HASH_LENGTH} '
                'caracteres.'
            )
            raise ApiException(msg)
        return valor

    def __validate_url(self, url: str | None) -> str:
        """
        Validate and return the base URL for the API.

        The trailing '/' is removed, if present. If the URL uses HTTP
        (unencrypted) and is not of a local server, a warning is issued,
        since the user's hash would travel unencrypted.

        :param str url: URL to validate.
        :return: Validated URL.
        :rtype: str
        """
        if url:
            valor = str(url).strip()
        else:
            valor = getenv('LIBREDTE_URL', self.__DEFAULT_URL).strip()
        valor = valor.rstrip('/')
        url_parseada = urlparse(valor)
        if (
            url_parseada.scheme == 'http'
            and url_parseada.hostname not in self.__LOCAL_HOSTS
        ):
            warnings.warn(
                f'La URL {valor} no usa HTTPS: el hash del usuario viajará '
                'sin cifrar.',
                UserWarning,
                stacklevel=3,
            )
        return valor

    def __generate_headers(self) -> dict[str, str]:
        """
        Generate and return the default headers for the requests.

        :return: Default headers.
        :rtype: dict
        """
        return {
            'User-Agent': 'LibreDTE: Cliente de API en Python.',
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        }

    def set_ssl(self, ssl_check: bool = True) -> bool:
        """
        Set the SSL options for the HTTP connections.

        This method enables or disables the verification of the server's SSL
        certificate. If enabled, the HTTP connections will verify the
        server's SSL certificate; if disabled, they will not.

        :param bool ssl_check: Whether the SSL certificate of the host must
            be verified. Default is True.

        :return: The updated status of the SSL verification.
        :rtype: bool

        Usage example:
        client.set_ssl(False)  # Disables the SSL verification
        """
        self.ssl_check = ssl_check
        return self.ssl_check

    def set_contribuyente(self, rut: int | str | None = None) -> int | None:
        """
        Set the taxpayer's RUT for the API requests.

        This method sets the RUT of the taxpayer that will be used in the
        subsequent requests. If a RUT is given, it is used; otherwise, it is
        taken from the 'LIBREDTE_RUT' environment variable.

        :param rut: RUT of the taxpayer to set, with or without check digit.
            If None, it is taken from the 'LIBREDTE_RUT' environment
            variable. If '', the taxpayer is removed.
        :type rut: int, str, optional
        :return: The RUT of the configured taxpayer, or None if there is
            none.
        :rtype: int
        :raises ApiException: If the RUT is invalid (see
            :func:`_parsear_rut`). The configured taxpayer is kept.
        """
        valor = rut if rut is not None else getenv('LIBREDTE_RUT')
        if isinstance(valor, str):
            valor = valor.strip()
        if valor is None or valor == '':
            self.rut = None
            return self.rut
        try:
            self.rut = _parsear_rut(valor)
        except (TypeError, ValueError) as error:
            msg = f'Valor de RUT inválido: {valor}'
            raise ApiException(msg) from error
        return self.rut

    def set_hash(self, api_hash: str | None) -> None:
        """
        Set the HTTP basic authentication using a given hash.

        This method takes a hash, validates (or transforms) it into a
        username through `__validate_hash` and sets the HTTP basic
        authentication for use in future HTTP requests. The password is set
        to a default value 'X'.

        :param str api_hash: A hash that is validated and used to set the
            username in the HTTP basic authentication.
        """
        username = self.__validate_hash(api_hash)
        password = 'X'
        self.http_auth = HTTPBasicAuth(username, password)

    def set_ambiente_sii(
        self,
        ambiente: int | str | None = None,
    ) -> int | None:
        """
        Set the SII environment for the API requests.

        This method sets the environment of the SII (Servicio de Impuestos
        Internos, the Chilean IRS), production or testing, that will be used
        in the subsequent requests. The environment can be given directly or
        taken from the 'LIBREDTE_AMBIENTE' environment variable. The valid
        values are identifiers for production ('0', 'produccion', 'prod',
        'palena') and testing ('1', 'pruebas', 'test', 'maullin'),
        case-insensitive.

        :param ambiente: Identifier of the environment to set. If None, it
            is taken from the 'LIBREDTE_AMBIENTE' environment variable.
        :type ambiente: int, str, optional
        :return: The configured SII environment
            (:attr:`AMBIENTE_SII_PRODUCCION` or :attr:`AMBIENTE_SII_PRUEBAS`),
            or None if it was not set.
        :rtype: int
        :raises ApiException: If the value given for the environment is
            invalid.
        """
        valor = ambiente if ambiente is not None else getenv(
            'LIBREDTE_AMBIENTE',
        )
        self.ambiente_sii = None
        if valor is not None and valor != '':
            texto = str(valor).strip()
            clave = texto.lower()
            if clave in ('0', 'produccion', 'prod', 'palena'):
                self.ambiente_sii = self.AMBIENTE_SII_PRODUCCION
            elif clave in ('1', 'pruebas', 'test', 'maullin'):
                self.ambiente_sii = self.AMBIENTE_SII_PRUEBAS
            else:
                msg = f'Valor de Ambiente SII inválido: {texto}'
                raise ApiException(msg)
        return self.ambiente_sii

    def get(
        self,
        resource: str,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        """
        Make a GET request to a resource of the LibreDTE API.

        :param str resource: API resource to consume.
        :param dict headers: Additional headers for the request. If None,
            the default headers are used.
        :return: Response object of the HTTP request.
        :rtype: requests.Response
        :raises ApiException: Raised if an error occurs in the HTTP request,
            such as connection, timeout or HTTP errors.
        """
        return self.__request('GET', resource, headers=headers)

    def post(
        self,
        resource: str,
        data: Mapping[str, object] | Sequence[object] | str | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        """
        Make a POST request to a resource of the LibreDTE API.

        :param str resource: API resource to consume.
        :param dict, str data: Data to send with the request. If it is a
            dictionary, it is encoded as JSON.
        :param dict headers: Additional headers for the request. If None,
            the default headers are used.
        :return: Response object of the HTTP request.
        :rtype: requests.Response
        :raises ApiException: Raised if an error occurs in the HTTP request,
            such as connection, timeout or HTTP errors.
        """
        return self.__request('POST', resource, data, headers)

    def __request(
        self,
        method: Literal['GET', 'POST'],
        resource: str,
        data: Mapping[str, object] | Sequence[object] | str | None = None,
        headers: Mapping[str, str] | None = None,
    ) -> requests.Response:
        """
        Make an HTTP request (private method).

        :param str method: HTTP method to use.
        :param str resource: API resource to request.
        :param dict data: Data to send in the request (optional).
        :param dict headers: Additional headers for the request (optional).
        :return: Response of the request.
        :rtype: requests.Response
        :raises ApiException: If the data cannot be encoded as JSON or if
            there is a connection, timeout or HTTP error.
        """
        api_path = f'/api/{resource}'
        full_url = urljoin(self.url + '/', api_path.lstrip('/'))
        extra_params: dict[str, str | int] = {'_version': self.version}
        if self.rut is not None:
            extra_params['_contribuyente_rut'] = self.rut
        if self.ambiente_sii is not None:
            extra_params['_contribuyente_certificacion'] = self.ambiente_sii
        full_url = self.__add_parameters_to_url(full_url, extra_params)
        request_headers = {**self.headers, **(headers or {})}
        body: str | None
        if data is None:
            body = None
        elif isinstance(data, str):
            body = data
        else:
            try:
                body = json.dumps(data)
            except (TypeError, ValueError) as error:
                # TypeError: non-serializable type; ValueError: circular
                # reference or a value that is not valid in JSON.
                msg = f'Error al codificar los datos en JSON: {error}'
                raise ApiException(msg) from error
        try:
            response = self.session.request(
                method,
                full_url,
                data=body,
                headers=request_headers,
                auth=self.http_auth,
                verify=self.ssl_check,
                timeout=self.timeout,
                # A redirect would turn a POST into a GET and lose its data:
                # it is reported as an error (see
                # __check_and_return_response)
                allow_redirects=False,
            )
        # Timeout goes before ConnectionError: ConnectTimeout inherits from
        # both and is a timeout.
        except requests.exceptions.Timeout as error:
            msg = f'Error de timeout: {error}'
            raise ApiException(msg) from error
        except requests.exceptions.ConnectionError as error:
            msg = f'Error de conexión: {error}'
            raise ApiException(msg) from error
        except requests.exceptions.RequestException as error:
            msg = f'Error en la solicitud: {error}'
            raise ApiException(msg) from error
        return self.__check_and_return_response(response)

    def __add_parameters_to_url(
        self,
        url: str,
        params: Mapping[str, str | int],
    ) -> str:
        """
        Add or update parameters in the given URL.

        This function takes a URL and a dictionary of parameters, and returns
        a new URL with the parameters added or updated. If a parameter
        already exists in the URL, its value is updated; if it does not
        exist, the parameter is added.

        :param str url: The original URL to which the parameters are added.
        :param dict params: A dictionary of parameters and values to add to
            the URL.
        :return: The URL with the parameters added or updated.
        :rtype: str
        """
        # Split the URL into its components
        parsed_url = urlparse(url)

        # Extract and modify the query parameters
        query_params: dict[str, list[str] | str | int] = {
            # keep_blank_values: the filters with an empty value are kept
            **parse_qs(parsed_url.query, keep_blank_values=True),
            **params,
        }

        # Rebuild the query string
        new_query_string = urlencode(query_params, doseq=True)

        # Rebuild the full URL
        return urlunparse(
            (
                parsed_url.scheme,
                parsed_url.netloc,
                parsed_url.path,
                parsed_url.params,
                new_query_string,
                parsed_url.fragment,
            ),
        )

    def __check_and_return_response(
        self,
        response: requests.Response,
    ) -> requests.Response:
        """
        Check the response of the HTTP request and handle the errors.

        :param requests.Response response: Response object of requests.
        :return: Validated response.
        :rtype: requests.Response
        :raises ApiException: If the response contains an HTTP error or a
            redirect.
        """
        if (
            self.raise_for_status
            and HTTPStatus.MULTIPLE_CHOICES
            <= response.status_code
            < HTTPStatus.BAD_REQUEST
        ):
            location = response.headers.get('Location', '')
            msg = (
                f'La API respondió con una redirección a "{location}". '
                'Revise la URL configurada (LIBREDTE_URL), por ejemplo si '
                'debe usar https.'
            )
            raise ApiException(msg, response.status_code)
        if response.status_code != HTTPStatus.OK and self.raise_for_status:
            try:
                response.raise_for_status()
            except requests.exceptions.HTTPError as error:
                message, params = self.__get_error(response)
                raise ApiException(
                    message,
                    response.status_code,
                    params,
                ) from error
        return response

    def __get_error(
        self,
        response: requests.Response,
    ) -> tuple[str, dict[str, object] | None]:
        """
        Get the message and the data of an HTTP response with an error.

        The message is the body of the response if it is a JSON string, or
        its 'message' field if it is a JSON object. If it is a JSON object,
        it is also returned in full, as the parameters of the error.

        :param requests.Response response: HTTP response with an error.
        :return: Error message and JSON object of the response (or None).
        :rtype: tuple
        """
        try:
            body: object = response.json()
        except requests.exceptions.JSONDecodeError:
            return (
                f'Error al decodificar los datos en JSON: {response.text}',
                None,
            )
        if isinstance(body, str):
            return body, None
        if _is_dict(body):
            return str(body.get('message', 'Error desconocido.')), body
        return 'Error desconocido.', None

    def create_link(
        self,
        resource: str | None,
        rut: int | str | None = None,
    ) -> str:
        """
        Create a link to a specific resource on the LibreDTE platform.

        :param str resource: Resource to access on the LibreDTE platform.
        :param int rut: RUT of the taxpayer in LibreDTE with which the
            resource is to be used, with or without check digit. If None,
            the RUT stored in the class is used; any other value (even '' or
            0) must be a valid RUT.
        :return: URL built to access the specified resource.
        :rtype: str
        :raises ApiException: If the RUT is invalid or missing.

        .. note::
            If the base64-encoded resource contains '/', LibreDTE receives
            it truncated: its router splits the path by '/' before decoding
            it.
        """
        # Only None uses the client's RUT: an explicit '' or 0 is an error,
        # not the client's taxpayer
        valor = rut if rut is not None else self.rut
        msg = f'Valor de RUT inválido: {valor}'
        if valor is None:
            raise ApiException(msg)
        try:
            rut_numero = _parsear_rut(valor)
        except (TypeError, ValueError) as error:
            raise ApiException(msg) from error
        link = f'{self.url}/dte/contribuyentes/seleccionar/{rut_numero}'
        if resource:
            resource_base64 = base64.b64encode(
                resource.encode('utf-8'),
            ).decode('utf-8')
            # '+' is escaped: the server would decode it as a space
            link = f'{link}/{quote(resource_base64, safe="")}'
        return link


# Valid check digits of a RUT (the result of modulo 11: 0-9, or K for 10)
_DV_VALIDOS = '0123456789K'


def _parsear_rut(rut: int | str) -> int:
    """
    Parse a RUT and return its number, without check digit.

    The RUT can be a positive integer (not a bool, although bool is a
    subclass of int), or a text with or without dots and with or without
    check digit: '76192083', '76.192.083' or '76.192.083-9'. If it has a
    check digit, it must be a single character, 0-9 or K (in either case),
    after the only '-'. The check digit's format is validated, not whether
    it matches the number.

    :param rut: RUT to parse.
    :type rut: int, str
    :return: Number of the RUT, without check digit.
    :rtype: int
    :raises TypeError: If the RUT is a bool.
    :raises ValueError: If the RUT is not valid.
    """
    if isinstance(rut, bool):
        msg = 'El RUT no puede ser un booleano.'
        raise TypeError(msg)
    if isinstance(rut, int):
        numero = rut
    else:
        texto = rut.strip().replace('.', '')
        numero_texto, guion, digito = texto.partition('-')
        if guion and (len(digito) != 1 or digito.upper() not in _DV_VALIDOS):
            msg = f'Dígito verificador inválido: {digito!r}'
            raise ValueError(msg)
        if not numero_texto.isdecimal():
            msg = f'El número del RUT no es válido: {numero_texto!r}'
            raise ValueError(msg)
        numero = int(numero_texto)
    if numero <= 0:
        msg = f'El número del RUT debe ser positivo: {numero}'
        raise ValueError(msg)
    return numero


def _is_dict(value: object) -> TypeIs[dict[str, object]]:
    """
    Check whether the value is a dictionary (a JSON object).

    Unlike ``isinstance(value, dict)``, it tells the type checkers that the
    keys are strings, as in a JSON object.

    :param object value: Value to check.
    :return: Whether the value is a dictionary.
    :rtype: bool
    """
    return isinstance(value, dict)


class ApiException(Exception):

    """
    Custom exception for errors in the API client.

    :param str message: Error message.
    :param int code: Error code (optional).
    :param dict params: Additional parameters of the error (optional). In
        HTTP errors it is the JSON object of the response, if any.
    """

    def __init__(
        self,
        message: str,
        code: int | None = None,
        params: Mapping[str, object] | None = None,
    ) -> None:
        """
        Initialize the exception with its message, code and parameters.

        :param str message: Error message.
        :param int code: Error code (optional).
        :param dict params: Additional parameters of the error (optional).
        """
        self.message = message
        self.code = code
        self.params = params
        super().__init__(message)

    def __str__(self) -> str:
        """
        Return a string representation of the error.

        The representation gives a clear context of the problem: it includes
        the "[LibreDTE]" prefix, followed by the error code if present, and
        the error message.

        If an error code is given, the format is:
        "[LibreDTE] Error {code}: {message}"

        If no error code is given, the format is:
        "[LibreDTE] {message}"

        :return: A string that represents the error in a clear and concise
            way.
        """
        if self.code is not None:
            return f'[LibreDTE] Error {self.code}: {self.message}'
        return f'[LibreDTE] {self.message}'


class ApiBase:

    """
    Base class for the classes that consume the API (wrappers).

    :param str api_hash: Authentication hash of the user. If None, it is
        taken from the LIBREDTE_HASH environment variable.
    :param str api_url: Base URL of the LibreDTE service. If None, it is
        taken from the LIBREDTE_URL environment variable, or the default URL
        is used.
    :param str api_version: Version of the API to use. By default, a
        predefined version is used.
    :param bool api_raise_for_status: Whether to raise an exception
        automatically for HTTP error responses. Default is True.
    """

    def __init__(
        self,
        api_hash: str | None = None,
        api_url: str | None = None,
        api_version: str | None = None,
        api_raise_for_status: bool = True,
        api_timeout: float | tuple[float, float] | None = (
            ApiClient.DEFAULT_TIMEOUT
        ),
    ) -> None:
        """
        Initialize the API client used by the wrappers.

        :param str api_hash: Authentication hash of the user.
        :param str api_url: Base URL of the LibreDTE service.
        :param str api_version: Version of the API to use.
        :param bool api_raise_for_status: Whether to raise an exception
            automatically for HTTP error responses.
        :param api_timeout: Maximum waiting time of the requests, in seconds
            (see :class:`ApiClient`).
        :type api_timeout: float, tuple, optional
        """
        self.client = ApiClient(
            api_hash,
            api_url,
            api_version,
            api_raise_for_status,
            api_timeout,
        )

    @staticmethod
    def _ruta(recurso: str, *valores: str | int) -> str:
        """
        Build the path of an API resource, with its values escaped.

        Each value (RUT, DTE type, folio, code) is escaped so that it does
        not change the path: for example, a '+' of a base64 code would reach
        the server as a space.

        :param str recurso: Fixed path of the resource, for example
            '/dte/dte_emitidos/info'.
        :param valores: Values that are added to the path.
        :return: Path of the resource with its values.
        :rtype: str
        :raises ApiException: If a value is empty, is '.' or '..', or
            contains '/', since it would take the request to another
            resource.
        """
        segmentos = [recurso]
        for valor in valores:
            texto = str(valor)
            if texto in ('', '.', '..') or '/' in texto:
                msg = f'Valor inválido para la URL de la API: {texto!r}'
                raise ApiException(msg)
            segmentos.append(quote(texto, safe=''))
        return '/'.join(segmentos)

    @staticmethod
    def _query(filtros: Mapping[str, object] | None) -> str:
        """
        Encode the filters as URL parameters (query string).

        Booleans are sent as 1 and 0: the API (PHP) interprets the string
        "False" as true.

        :param dict filtros: Filters to encode, or None.
        :return: Encoded parameters, or '' if there are no filters.
        :rtype: str
        """
        if filtros is None:
            return ''
        return urlencode(
            {
                nombre: int(valor) if isinstance(valor, bool) else valor
                for nombre, valor in filtros.items()
            },
        )
