import sys, verovio
tk = verovio.toolkit()
tk.setOptions({"pageWidth": 2600, "pageHeight": 6000, "scale": 50, "adjustPageHeight": True, "breaks": "auto",
               "footer": "none", "header": "none", "pageMarginLeft": 40, "pageMarginRight": 40, "pageMarginTop": 30, "pageMarginBottom": 30})
tk.loadFile(sys.argv[1])
print('pages', tk.getPageCount())
for p in range(1, tk.getPageCount()+1):
    open(sys.argv[2] + '_p%d.svg' % p, 'w').write(tk.renderToSVG(p))
