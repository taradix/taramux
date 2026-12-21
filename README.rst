TaraMux
=======

.. image:: https://github.com/taradix/taramux/actions/workflows/test.yml/badge.svg
   :target: https://github.com/taradix/taramux/actions/workflows/test.yml
   :alt: Test

Reverse proxy with dynamic DNS.

Setup
-----

Copy ``.env.example`` to ``.env`` and fill in the values:

.. code-block:: text

    cp .env.example .env

Issue the first certificate, as described in `taracert
<https://github.com/taradix/taracert#first-certificate>`_.

Deploy:

.. code-block:: text

    make deploy

A push to main deploys to morbo and bender, one at a time. Each host has a
compose file, ``compose.<host>.yml``, with its nginx config and the networks
of the projects behind it, and a GitHub environment of the same name with the
``SSH_HOST``, ``SSH_USER``, ``SSH_PRIVATE_KEY`` and ``SSH_PORT`` secrets. Why
taramux owns the web ports of its hosts is in `docs/adr/0001-taramux-owns-the-web-ports.rst
<docs/adr/0001-taramux-owns-the-web-ports.rst>`_.


Contributing
------------

See `how to contribute <https://github.com/taradix/.github/blob/main/docs/CONTRIBUTING.md>`_.
