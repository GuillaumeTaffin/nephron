# The page, on http://127.0.0.1:4173, until Ctrl+C. First: just build
serve:
    python3 -m http.server 4173 --bind 127.0.0.1 --directory ..

# How large the page's WebAssembly is.
size:
    @wc -c ../dist/web/chart.wasm
