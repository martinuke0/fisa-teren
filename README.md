# fisa-teren

How many kW roughly fit, and whether a single-phase service will reject them.

Phase limit, watts per square metre, and the usable-area factor are config. Eternit is a hard stop everywhere.

Stdlib only. Python 3.11+. No account, no server.

```bash
PYTHONPATH=src python -m fisa_teren examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

Edit `config/default.json` for the firm. Do not fork the logic for each client.

Screening numbers only. Not a stamped design and not the AFM guide.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
