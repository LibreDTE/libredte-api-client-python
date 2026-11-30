Unit tests
==========

.. important::
  When running tests, you must have the required environment variables configured in the test.env file. Please duplicate test.env-dist, rename it to test.env and fill in the required variables.

Before starting, you must configure at least the following environment variables:

.. code:: shell

    LIBREDTE_URL="https://libredte.cl"
    LIBREDTE_HASH="hash-libredte"
    LIBREDTE_RUT="66666666-6"

If ``LIBREDTE_HASH`` or ``LIBREDTE_RUT`` is missing, or the configuration is
invalid (for example, a malformed hash or an invalid ``LIBREDTE_AMBIENTE``),
the integration tests are skipped (they appear as *skipped*) instead of
failing. The ``api_client`` tests run anyway, since they do not use the real
API.

Optionally, the ``TEST_VERBOSE`` environment variable shows the results of
the tests on screen when set to ``1``, ``true``, ``si`` or ``yes``.

Running the unit tests requires the development environment, with Python
3.14 or later, the library and the development dependencies (``dev`` group
in ``pyproject.toml``). The environment is created in the ``venv`` folder
with:

.. code:: shell

    make install-dev

To run all the tests, use the following command:

.. code:: shell

    make tests

.. warning::
    The tests use the real API with the configured taxpayer: they issue
    temporary and real DTE (in the SII testing environment), pay charges
    and send emails. The temporary DTE they issue are deleted at the end of
    each test. To run only the set used by the CI, which does not issue real
    DTE, pay charges or send emails, use ``make tests-readonly``.

Or, with the environment activated (``source venv/bin/activate``):

.. code:: shell

    python3 tests/run.py

It is also possible to run a specific test file, indicating the file to use. Examples:

.. code:: shell

    python3 tests/run.py dte_facturacion.dte_temp.test_emitir_dte_temp
    python3 tests/run.py pagos_cobros_masivos.test_buscar_cobro_programado

You can also choose a single specific test, using its full path:

.. code:: shell

    python3 tests/run.py dte_facturacion.dte_temp.test_emitir_dte_temp.TestEmitirDteTemp.test_emitir_dte_temp

.. important::
    The ``dte_facturacion.dte_real`` tests use the most recent DTE issued in
    the last 30 days, and the ``dte_facturacion.dte_recibidos`` tests the
    most recent received DTE. If there is none, those tests are skipped
    (they appear as *skipped*). The ones that send emails are skipped if the
    ``TEST_EMAIL`` environment variable is not configured.

The ``api_client`` tests do not use the real API nor require the environment
variables: they simulate the API responses or use a local server:

.. code:: shell

    python3 tests/run.py api_client.test_configuracion
    python3 tests/run.py api_client.test_conexion
    python3 tests/run.py api_client.test_manejo_errores
    python3 tests/run.py api_client.test_url

Code review
-----------

Before submitting changes, the code must pass the linter (Ruff) and the
strict-mode type checks (MyPy and Pyright):

.. code:: shell

    make check