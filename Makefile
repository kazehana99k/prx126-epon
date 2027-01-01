.PHONY: test jobs
test:
	cd firmware && python3 test_onu.py && python3 test_reg.py && python3 test_vm.py && python3 test_pair.py
	cd epon && python3 selftest.py && python3 mkdelta.py
jobs:
	python3 tools/mkjob.py
	python3 tools/mkgate.py
