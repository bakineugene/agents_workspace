.PHONY: all
all:
	mkdir -p build ../Zim/Главная
	xelatex -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build main.tex
	xelatex -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build main.tex
	cp build/main.pdf ../Zim/Главная/Тетрадь-технолога.pdf
