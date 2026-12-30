# Argon offline typefaces

Ceylon Text (400) and Ceylon Display (700) are renamed Latin subsets of Google Sans and Montserrat. Their respective SIL OFL notices are included beside the fonts in the theme. No web font service is used. Layout rules and icon fonts are unchanged. Different glyph widths may change line wrapping.

Use [Google Fonts at d50d12f](https://github.com/google/fonts/tree/d50d12f162efc7bde4ce60f64b03949c56c9f317/ofl) and copy googlesans/GoogleSans[GRAD,opsz,wght].ttf and montserrat/Montserrat[wght].ttf into a directory as googlesans.ttf and montserrat.ttf. Run python scripts/generate-argon-fonts.py DIRECTORY with the dependencies in its docstring. The generator pins source digests. SDK staging checks input and output hashes before packaging.
