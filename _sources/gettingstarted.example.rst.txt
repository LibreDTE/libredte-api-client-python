Example
============

Example of generating a temporary DTE
-------------------------------------

Before testing, integrating and/or using the API client, you need to have defined the environment variables beforehand.

.. seealso::
    For more information about this step, refer to the guide in :doc:`gettingstarted.setup`.

The following is a basic example of how to issue a DTE using the LibreDTE API client:

.. code:: python

    # Import of the API Client DTE library, and the json library.
    from libredte.api_client.dte import Dte
    from datetime import datetime
    import json

    # Instantiation of the API client
    dte = Dte()

    # Issuer RUT, with check digit.
    emisor_rut = '12345678-9'

    # Data of the temporary DTE to create.
    datos = {
        'Encabezado': {
            'IdDoc': {
                'TipoDTE': 33,
                'FchEmis': datetime.now().strftime("%Y-%m-%d"),
            },
            'Emisor': {
                'RUTEmisor': emisor_rut
            },
            'Receptor': {
                'RUTRecep': '60803000-K',
                'RznSocRecep': 'Servicio de Impuestos Internos (SII)',
                'GiroRecep': 'Administración Pública',
                'Contacto': '+56 2 3252 5575',
                'CorreoRecep': 'facturacionmipyme@sii.cl',
                'DirRecep': 'Teatinos 120',
                'CmnaRecep': 'Santiago',
            }
        },
        'Detalle': [
            {
                #'IndExe': 1, # for exempt items
                'NmbItem': 'Asesoría de LibreDTE',
                'QtyItem': 1,
                'PrcItem': 1000,
            }
        ],
        'Referencia': [
            {
                'TpoDocRef': 801,
                'FolioRef': 'OC123',
                'FchRef': '2015-10-01',
            }
        ],
    }

    # The HTTP request is made by calling a method of the API client,
    # and the response is stored.
    response = dte.emitir_dte_temporal(datos)
    # The content is converted to JSON format.
    dte_temporal = response.json()
    print('\nGENERAR DTE TEMP', json.dumps(dte_temporal),'\n')

    # A real DTE is generated using the data of the temporary DTE just
    # generated.
    response = dte.emitir_dte_real(dte_temporal)
    dte_real = response.json()
    print('\nGENERAR DTE REAL', json.dumps(dte_real),'\n')

.. seealso::
    To learn more about the possible parameters and how to consume the API services, refer to the `LibreDTE documentation. <https://developers.libredte.cl/>`_
