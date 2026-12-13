#!/usr/bin/env python
import sys
from argparse import ArgumentParser

argparser = ArgumentParser(description='Get data of galaxies in the '\
                           'field of view from HyperLeda.')
argparser.add_argument('wcs_fits', metavar='input_wcs.fits',
                       help="input file (the 'wcs.fits' file output by '\
                       'astrometry.net).")
argparser.add_argument('tocats_json', metavar='output_tocats.json', nargs='?',
                       help="output file (data of galaxies from TOCats in '\
                       'json format). '\
                       'if omitted, output to stndard output.")
argparser.add_argument("-m", "--max-magnitude", dest="max_mag", type=float,
                       help="maximum total magnitude(it,vt,bt)", metavar="MAG")
argparser.add_argument("-f", "--force-overwrite", action="store_true",
                       help="force overwriting to output file.")
argparser.add_argument("--dry-run", dest="dryrun", action="store_true",
                       help="force overwriting to output file.")
args = argparser.parse_args()
if not args.wcs_fits:
    argparser.print_help(sys.stderr)
    exit(1)
if args.tocats_json:
    import os.path
    if (not args.force_overwrite) and os.path.exists(args.tocats_json):
        input = input("output file '" + args.tocats_json +
                      "' exists. overwrite? > ")
        if input.upper() != 'YES':
            print('bye.')
            sys.exit()
            
import json
import urllib.request
from astropy import units as u
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord

hdu = fits.open(args.wcs_fits)[0]
w = WCS(hdu.header, fix=False)
image_w = hdu.header['IMAGEW']
image_h = hdu.header['IMAGEH']

sky_top_left = w.pixel_to_world(0, 0)
sky_top_right = w.pixel_to_world(image_w, 0)
sky_bottom_left = w.pixel_to_world(0, image_h)
sky_bottom_right = w.pixel_to_world(image_w, image_h)
sky_center = w.pixel_to_world(image_w/2, image_h/2)

fov = sky_top_left.separation(sky_bottom_right)

ra = sky_center.ra.degree
dec = sky_center.dec.degree
radius = fov.degree / 2.0

mag_where = ""
if args.max_mag:
    mm = args.max_mag
    mag_where = f"AND((it<={mm})OR(vt<={mm})OR(bt<={mm}))"

where = f"(objtype=\"G\"){mag_where}"

if args.dryrun:
    print(f"WHERE {where}")
    exit(0)

tocats = "https://cats.oas.inaf.it/hypl_meandata/"
query = urllib.parse.urlencode({
    'radius': radius,
    'ra': ra,
    'dec': dec,
    'where': where,
    'limit': 1000
})

req = urllib.request.Request(f"{tocats}{query}&json")
#print(req.get_full_url())
with urllib.request.urlopen(req) as res:
    if args.tocats_json:
        with open(args.tocats_json, 'wb') as out:
            out.write(res.read())
    else:
        sys.stdout.buffer.write(res.read())
