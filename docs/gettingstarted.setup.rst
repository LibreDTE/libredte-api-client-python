Configuration
=============

Authentication in LibreDTE
--------------------------

The simplest, and recommended, approach is to use an environment variable
with the `user hash <https://libredte.cl/usuarios/perfil#datos:hashField>`_,
which will be detected automatically by the client:

.. code:: shell

    export LIBREDTE_HASH="your-user-hash-here"

If you do not want to use an environment variable, you must pass the user
hash when instantiating the objects. Example:

.. code:: python

    import libredte
    LIBREDTE_HASH="your-user-hash-here"
    client = libredte.api_client.ApiClient(LIBREDTE_HASH)

If you use LibreDTE Community Edition, you must also configure the URL
of your server. Example:

.. code:: shell

    export LIBREDTE_URL="https://libredte.example.com"

And if you want to do it without the environment variable, you must pass
the URL as the second parameter of the client constructor:

.. code:: python

    import libredte
    LIBREDTE_HASH="your-user-hash-here"
    LIBREDTE_URL="https://libredte.example.com"
    client = libredte.api_client.ApiClient(LIBREDTE_HASH, LIBREDTE_URL)

.. note::
  The URL must use HTTPS: with ``http://`` the user hash travels
  unencrypted, and the client emits a warning (except for ``localhost``). If
  the server responds with a redirect (for example, from ``http://`` to
  ``https://``), the client does not follow it and raises ``ApiException``
  indicating the URL it redirects to: configure that URL.

Taxpayer and SII environment
----------------------------

The client also automatically detects the RUT of the taxpayer it operates
with and the SII environment (production or testing), which are sent with
every request to the API:

.. code:: shell

    export LIBREDTE_RUT="76192083-9"
    export LIBREDTE_AMBIENTE="pruebas"

The RUT can be given with or without its check digit. The valid values for
the environment are ``0``, ``produccion``, ``prod`` or ``palena`` for
production, and ``1``, ``pruebas``, ``test`` or ``maullin`` for testing,
case-insensitive.

They can also be configured without environment variables, using the
client's methods:

.. code:: python

    client.set_contribuyente('76192083-9')
    client.set_ambiente_sii(client.AMBIENTE_SII_PRUEBAS)

Timeout
-------

Requests wait at most 10 seconds to connect and 300 seconds to receive the
response. This can be changed when creating the client, or with
``api_timeout`` in the API classes (``Dte``, ``Cobros``, etc.):

.. code:: python

    from libredte.api_client.dte import Dte
    dte = Dte(api_timeout=(5, 60))  # 5 s to connect, 60 s for the response
    dte = Dte(api_timeout=None)     # no timeout

If the time is exceeded, ``ApiException`` is raised with the message
"Error de timeout" (timeout error).

If it cannot connect to the server, the client retries up to 3 times
(waiting 0, 1 and 2 seconds). A request that reached the server is not
retried, since operations such as issuing a DTE must not be repeated.
