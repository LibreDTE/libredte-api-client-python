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
API responses used by the tests, validated when they are read.

Each type declares only the fields that the tests read. The fields come from
the API code (LibreDTE controllers and queries), since the published OpenAPI
schema does not document these responses.

The API returns the database integers as a number or as text (depending on
the PHP version), so RUTs, DTE types, folios and totals are accepted as
``int`` or ``str``: the client accepts both in the URLs.

If a response does not have the expected shape, the test fails showing what
was received, instead of failing later with a ``KeyError``.
"""

from collections.abc import Mapping
from typing import TypedDict, TypeIs

import requests

# Accepted types for each field: integer (as number or text) or text.
_ENTERO: tuple[type, ...] = (int, str)
_TEXTO: tuple[type, ...] = (str,)


class DteTemporal(TypedDict):

    """Created temporary DTE (POST /dte/documentos/emitir)."""

    emisor: int | str
    receptor: int | str
    dte: int | str
    codigo: str


class DteTemporalBuscado(TypedDict):

    """
    DTE of the temporary DTE search (POST /dte/dte_tmps/buscar/...).

    It does not include the issuer: it is the taxpayer of the search.
    """

    receptor: int | str
    dte: int | str
    codigo: str


class DteEmitido(TypedDict):

    """
    DTE of the issued DTE search (POST /dte/dte_emitidos/buscar).

    It does not include the issuer: it is the taxpayer of the search.
    """

    dte: int | str
    folio: int | str
    fecha: str
    total: int | str


class DteRecibido(TypedDict):

    """
    DTE of the received DTE search (POST /dte/dte_recibidos/buscar).

    It does not include the receiver: it is the taxpayer of the search.
    """

    emisor: int | str
    dte: int | str
    folio: int | str
    fecha: str


class Cobro(TypedDict):

    """Charge of a temporary DTE (GET /dte/dte_tmps/cobro/...)."""

    codigo: str


def _es_objeto(valor: object) -> TypeIs[dict[str, object]]:
    """Tell whether the value is a JSON object."""
    return isinstance(valor, dict)


def _es_lista(valor: object) -> TypeIs[list[object]]:
    """Tell whether the value is a JSON array."""
    return isinstance(valor, list)


def _tiene_campos(
    valor: object,
    campos: Mapping[str, tuple[type, ...]],
) -> bool:
    """Tell whether the value is a JSON object with the fields and types."""
    if not _es_objeto(valor):
        return False
    return all(
        nombre in valor
        and isinstance(valor[nombre], tipos)
        and not isinstance(valor[nombre], bool)
        for nombre, tipos in campos.items()
    )


def es_dte_temporal(valor: object) -> TypeIs[DteTemporal]:
    """Tell whether the value is a temporary DTE."""
    return _tiene_campos(
        valor,
        {
            'emisor': _ENTERO,
            'receptor': _ENTERO,
            'dte': _ENTERO,
            'codigo': _TEXTO,
        },
    )


def es_dte_temporal_buscado(valor: object) -> TypeIs[DteTemporalBuscado]:
    """Tell whether the value is a DTE of the temporary DTE search."""
    return _tiene_campos(
        valor,
        {'receptor': _ENTERO, 'dte': _ENTERO, 'codigo': _TEXTO},
    )


def es_dte_emitido(valor: object) -> TypeIs[DteEmitido]:
    """Tell whether the value is a DTE of the issued DTE search."""
    return _tiene_campos(
        valor,
        {
            'dte': _ENTERO,
            'folio': _ENTERO,
            'fecha': _TEXTO,
            'total': _ENTERO,
        },
    )


def es_dte_recibido(valor: object) -> TypeIs[DteRecibido]:
    """Tell whether the value is a DTE of the received DTE search."""
    return _tiene_campos(
        valor,
        {
            'emisor': _ENTERO,
            'dte': _ENTERO,
            'folio': _ENTERO,
            'fecha': _TEXTO,
        },
    )


def es_cobro(valor: object) -> TypeIs[Cobro]:
    """Tell whether the value is a charge."""
    return _tiene_campos(valor, {'codigo': _TEXTO})


def es_lista_dte_temporales(
    valor: object,
) -> TypeIs[list[DteTemporalBuscado]]:
    """Tell whether the value is a list of temporary DTE."""
    return _es_lista(valor) and all(
        es_dte_temporal_buscado(item) for item in valor
    )


def es_lista_dte_emitidos(valor: object) -> TypeIs[list[DteEmitido]]:
    """Tell whether the value is a list of issued DTE."""
    return _es_lista(valor) and all(es_dte_emitido(item) for item in valor)


def es_lista_dte_recibidos(valor: object) -> TypeIs[list[DteRecibido]]:
    """Tell whether the value is a list of received DTE."""
    return _es_lista(valor) and all(es_dte_recibido(item) for item in valor)


def _invalida(response: requests.Response, esperado: str) -> AssertionError:
    """Test error for a response that does not have the expected shape."""
    return AssertionError(
        f'La respuesta de {response.url} no es {esperado}: {response.text}',
    )


def leer_objeto(response: requests.Response) -> dict[str, object]:
    """
    Read a response that must be a JSON object.

    :param requests.Response response: API response.
    :return: JSON object of the response.
    :raises AssertionError: If the response is not a JSON object.
    """
    datos: object = response.json()
    if not _es_objeto(datos):
        raise _invalida(response, 'un objeto JSON')
    return datos


def leer_dte_temporal(response: requests.Response) -> DteTemporal:
    """
    Read the response of issuing a temporary DTE.

    :param requests.Response response: API response.
    :return: Created temporary DTE.
    :raises AssertionError: If the response is not a temporary DTE.
    """
    datos: object = response.json()
    if not es_dte_temporal(datos):
        raise _invalida(response, 'un DTE temporal')
    return datos


def leer_dtes_emitidos(response: requests.Response) -> list[DteEmitido]:
    """
    Read the response of the search of issued DTE.

    :param requests.Response response: API response.
    :return: Issued DTE found.
    :raises AssertionError: If the response is not a list of issued DTE.
    """
    datos: object = response.json()
    if not es_lista_dte_emitidos(datos):
        raise _invalida(response, 'un listado de DTE emitidos')
    return datos


def leer_dtes_recibidos(response: requests.Response) -> list[DteRecibido]:
    """
    Read the response of the search of received DTE.

    :param requests.Response response: API response.
    :return: Received DTE found.
    :raises AssertionError: If the response is not a list of received
        DTE.
    """
    datos: object = response.json()
    if not es_lista_dte_recibidos(datos):
        raise _invalida(response, 'un listado de DTE recibidos')
    return datos


def leer_cobro(response: requests.Response) -> Cobro:
    """
    Read the response of the charge of a temporary DTE.

    :param requests.Response response: API response.
    :return: Charge of the temporary DTE.
    :raises AssertionError: If the response is not a charge.
    """
    datos: object = response.json()
    if not es_cobro(datos):
        raise _invalida(response, 'un cobro')
    return datos


def leer_lista_objetos(response: requests.Response) -> list[dict[str, object]]:
    """
    Read a response that must be a JSON array of objects.

    :param requests.Response response: API response.
    :return: Objects of the JSON array.
    :raises AssertionError: If the response is not an array of objects.
    """
    datos: object = response.json()
    if not _es_lista(datos):
        raise _invalida(response, 'un arreglo JSON')
    objetos: list[dict[str, object]] = []
    for item in datos:
        if not _es_objeto(item):
            raise _invalida(response, 'un arreglo de objetos JSON')
        objetos.append(item)
    return objetos


def leer_texto(response: requests.Response) -> str:
    """
    Read a response that must be a JSON string (e.g. a base64 XML).

    :param requests.Response response: API response.
    :return: Text of the response.
    :raises AssertionError: If the response is not a JSON string.
    """
    datos: object = response.json()
    if not isinstance(datos, str):
        raise _invalida(response, 'un texto JSON')
    return datos


def leer_booleano(response: requests.Response) -> bool:
    """
    Read a response that must be a JSON boolean.

    :param requests.Response response: API response.
    :return: Boolean of the response.
    :raises AssertionError: If the response is not a JSON boolean.
    """
    datos: object = response.json()
    if not isinstance(datos, bool):
        raise _invalida(response, 'un booleano JSON')
    return datos


def leer_dte_emitido(response: requests.Response) -> DteEmitido:
    """
    Read a response that must be an issued (real) DTE.

    :param requests.Response response: API response.
    :return: Issued DTE.
    :raises AssertionError: If the response is not an issued DTE.
    """
    datos: object = response.json()
    if not es_dte_emitido(datos):
        raise _invalida(response, 'un DTE emitido')
    return datos


def leer_dte_recibido(response: requests.Response) -> DteRecibido:
    """
    Read a response that must be a received DTE.

    :param requests.Response response: API response.
    :return: Received DTE.
    :raises AssertionError: If the response is not a received DTE.
    """
    datos: object = response.json()
    if not es_dte_recibido(datos):
        raise _invalida(response, 'un DTE recibido')
    return datos


def leer_dtes_temporales(
    response: requests.Response,
) -> list[DteTemporalBuscado]:
    """
    Read the response of the search of temporary DTE.

    :param requests.Response response: API response.
    :return: Temporary DTE found.
    :raises AssertionError: If the response is not a list of temporary
        DTE.
    """
    datos: object = response.json()
    if not es_lista_dte_temporales(datos):
        raise _invalida(response, 'un listado de DTE temporales')
    return datos
