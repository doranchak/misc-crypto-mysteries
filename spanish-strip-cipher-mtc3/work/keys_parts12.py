"""Recovered keys for MTC3 Spanish Strip Cipher Parts 1 and 2 (shared by check_part*.py and build_report.py)."""
# Part 1: letter -> homophones in the cyclic order the encipherer used them ('sequential' selection)
CYCLES1 = {
    "A": "30 27 04 08", "B": "41 99 26 74", "C": "15 13 32 89", "D": "76 69 68 47",
    "E": "84 66 35 43", "F": "92 82", "G": "48 54 94", "I": "39 40 57 55",
    "K": "93 20", "L": "19 65 45", "M": "24 46 33", "N": "53 80 50 42",
    "O": "90 14 98", "P": "23 78", "Q": "28", "R": "81 91 60 96",
    "S": "21 17 29 97", "T": "01 44 02", "U": "03 07 71 18", "V": "51 58",
    "X": "85", "Y": "63 64",
}
# Part 2: letter -> homophones (random selection, sorted)
GROUPS2 = {
    "A": "15 36 71", "B": "16 39 46", "C": "25 50 80 95", "D": "10 23 51 75",
    "E": "28 55 74 83", "F": "11 60", "G": "13 44 72", "H": "05 33 61 96",
    "I": "42 57 97", "K": "12 47", "L": "17 20 34 62", "M": "41 65 87",
    "N": "06 30 63 92", "O": "19 43 88 91", "P": "27 59", "Q": "04 31",
    "R": "07 49 67 85", "S": "21 77 99", "T": "14 45 68 93", "U": "66 98",
    "V": "40 78", "W": "03 38 64", "X": "53", "Y": "22 48 82",
}
PT1_SPACED = ("EL MINISTRO MARINA Y AIRE A PRESIDENTE GOBIERNO VASCO ESTAMOS EXAMINANDO LA IDEA DE ESTABLECER "
              "EN BILBAO UNA FABRICA AVIONES EN QUE SE CONSTRUIRIA BIEN EL APARATO AMERICANO MARTIN BOMBERS "
              "Y EL FOKKER RUEGO LE LLAME AL INGENIERO AERONAUTICO")
PT2_SPACED = ("THE NAVY AND AIR MINISTER TO PRESIDENT OF THE BASQUE GOVERNMENT WE ARE CONSIDERING THE IDEA "
              "TO ESTABLISH IN BILBAO AN AIRCRAFT FACTORY WHERE THE MACHINE MARTIN BOMBERS AND THE FOKKER "
              "CAN BE BUILT WELL I REQUEST YOU TO CALL THE AERONAUTICAL ENGINEER IN LAMIACO CERRO SERVICE "
              "AND EXPLAINING HIM THIS IDEA GIVEN THE CONDITIONS LET US KNOW THE KIND OF MATERIALS THAT "
              "WILL BE EMPLOYED IN BOTH MODELS")
