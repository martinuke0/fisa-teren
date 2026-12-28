.PHONY: test run

test:
	PYTHONPATH=src python -m unittest discover -s tests -v

run:
	PYTHONPATH=src python -m fisa_teren examples/sample.json
