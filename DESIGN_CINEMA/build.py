from pathlib import Path
r=Path(__file__).parent
read=lambda n:(r/n).read_text()
html='<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>KI ARENA — Cinema 04</title><style>'+read('card-template.css')+read('gallery.css')+'</style>'+read('gallery-body.html')+'<script>'+read('card-template.js')+'\nconst subjects='+read('examples.json').replace('</','<\\/')+';\n'+read('gallery.js')+'</script></html>'
(r/'GALERIE.html').write_text(html)
