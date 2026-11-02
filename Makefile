.PHONY: demo test experiments

demo:
	python3 -m src.demo

test:
	python3 -m unittest discover -v

experiments:
	python3 -m src.experiments --trials 50 --output results/trials.csv
