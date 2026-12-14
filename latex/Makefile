# latex/Makefile — Build báo cáo đồ án SkyInspect bằng latexmk + XeLaTeX
# Owner: P1 · Gate: Tuần 2–15

BUILD_DIR = build
MAIN = main

.PHONY: all pdf clean distclean

all: pdf

pdf:
	latexmk -xelatex -interaction=nonstopmode -halt-on-error -outdir=$(BUILD_DIR) $(MAIN).tex

clean:
	latexmk -C -outdir=$(BUILD_DIR) $(MAIN).tex

distclean:
	rm -rf $(BUILD_DIR)
