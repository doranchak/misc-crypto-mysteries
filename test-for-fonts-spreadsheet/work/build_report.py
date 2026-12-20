"""Build ../index.html from template.html + results/report_data.json + English glosses.
Usage: python3 -I build_report.py <report folder>
"""
import sys, json
root = sys.argv[1]
data = json.load(open(root + '/results/report_data.json'))
EN = {
 0: 'IM: import (customs regime)',
 1: '1) Coated board Batabak 515, basis weight 200 g/m², in sheets, multilayer, size 101 cm × 64 cm. Manufacturer "Metsa Board Corporation", Finland. Weight: 8086 kg; 2) 16 pallets;',
 2: 'kg',
 3: '246 (ISO 3166 numeric code of Finland)',
 4: 'FINLAND',
 5: '428 (meaning unclear; ISO numeric 428 = Latvia)',
 6: 'Sary-Agach (Saryagash)',
 7: 'O (one Cyrillic capital letter)',
 8: '"Metsa Board Corporation", Revontulenpuisto 2, FI 02100 Espoo, Finland',
 9: 'via transport company "Easmar Logistics Oy", Tehontie 8, FI 45200 Kouvola, Finland',
 10: '1) ENSOCOAT L Coated Multilayer Board, all layers bleached / coated board, bleached, multilayer (with all layers bleached (pure cellulose)), in sheets, basis weight 270 g/m², size 84 cm × 69 cm. Manufacturer "Stora Enso Oyj", Finland. Weight: 24459 k… [cut off at 254 characters]',
 11: '"Stora Enso Oyj", Imatra Mills, FI-55800 Imatra, Finland',
 12: '1) Label paper Niklapet, basis weight 80 g/m², width 72 cm, in rolls. Manufacturer "Papirnica Vevce D.O.O.", Slovenia. Weight: 5844 kg; 2) 8 rolls;',
 13: '705 (ISO 3166 numeric code of Slovenia)',
 14: 'SLOVENIA',
 15: '"Papirnica Vevce D.O.O.", Papirniska Pot 25, 1261 Ljubljana-Dobrunje, Slovenia',
 16: 'via transport company "AGCargo Sp. z o.o.", Poland; via transport company "Bilaks Sp. z o.o."',
 17: '15-008 Białystok, ul. Ryska 1, Poland; from Małaszewicze station, Poland',
 18: 'OOO "P" = "P" Ltd (limited liability company); the P is a Latin letter',
}
tpl = open(root + '/work/template.html', encoding='utf-8').read()
js = json.dumps(data, ensure_ascii=False).replace('</', '<\\/')
html = tpl.replace('__DATA__', js).replace('__EN__', json.dumps({str(k): v for k, v in EN.items()}, ensure_ascii=False))
open(root + '/index.html', 'w', encoding='utf-8').write(html)
print('wrote index.html', len(html))
