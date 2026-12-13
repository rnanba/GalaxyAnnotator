#!/usr/bin/env python
import sys
import re
import json
from astroquery.simbad import Simbad
from argparse import ArgumentParser

argparser = ArgumentParser(description="collect galaxy ids from simbad "\
                           "and save  to ids.json for "\
                           "'tocats-leda-to-galaxy.py'.")
argparser.add_argument("tocats_json", metavar='input_tocats.json',
                       help="input file (data of galaxies from TOCats in '\
                       'json format).")
argparser.add_argument("ids_json", metavar='output_ids.json',
                       nargs='?',
                       help="output file (object ids for "\
                       " 'tocats-leda-to-galaxy.py'). "\
                       "if omitted, output to stndard output.")
argparser.add_argument("-s", "--server", dest="simbad_server",
                       default="simbad.harvard.edu",
                       help="simbad server name")
argparser.add_argument("-f", "--force-overwrite", action="store_true",
                       help="force overwriting to output file.")
args = argparser.parse_args()

with open(args.tocats_json, 'r', encoding='utf-8') as f:
    tocats = json.load(f)

fields = list(tocats['metadata'].keys())
pgc_list = []
for obj in tocats['data']['objs']:
    rec = {}
    for i, f in enumerate(obj):
        if type(f) is str:
            f = f.strip()
            if f == '':
                f = None
        rec[fields[i]] = f
    pgc_list.append(f"PGC {rec['pgc']}")

simbad = Simbad(simbad_server=args.simbad_server)
simbad.add_votable_fields("ids")
simbad_result = simbad.query_objects(pgc_list)
alias_dict = {}
for row in simbad_result:
    pgc_name = row["user_specified_id"].strip()
    alias_dict[pgc_name] = {
        "ids": row["ids"].split("|"),
        "main_id": row["main_id"]
    }
output = json.dumps(alias_dict, indent=2, ensure_ascii=False)
if args.ids_json:
    with open(args.ids_json, 'w', encoding='utf-8') as out:
        out.write(output)
else:
    print(output)
