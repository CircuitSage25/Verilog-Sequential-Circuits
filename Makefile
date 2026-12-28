.PHONY: verify sim capture
verify:
	python3 scripts/verify.py
	python3 scripts/compare.py
	python3 scripts/faults.py
	python3 scripts/check.py

sim:
	python3 scripts/verify.py --sim

capture: verify
	python3 scripts/capture.py
