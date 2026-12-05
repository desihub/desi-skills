#!/usr/bin/env python3
"""Construct public DESI data URLs (or NERSC paths with --nersc).

Paths come from a per-release table, because the releases differ: EDR catalog
work should use the redshift VAC (vac/edr/zcat/fuji/v1.0), the original Fuji
zcatalog has no v1/ directory, and EDR LSS catalogs live under vac/edr/lss.
A product that does not exist for a release is an error, not a guessed URL.

--release is required on purpose: ask the user which release they want
(see the desi-data-access skill), rather than assuming one.
"""

import argparse


def nonnegative_int(text):
    """argparse type: an integer >= 0."""
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError(f"must be >= 0, got {value}")
    return value

HTTPS_ROOT = "https://data.desi.lbl.gov/public"
NERSC_ROOT = "/dvs_ro/cfs/cdirs/desi/public"

# {release: {product: template}}. Templates may use {specprod}, {version},
# {survey}, {program}, {group}, {healpix}, {tileid}, {night}.
RELEASES = {
    "dr1": {
        "specprod": "iron",
        "default_survey": "main",
        "surveys": ["cmx", "main", "special", "sv1", "sv2", "sv3"],
        "versions": {"zcatalog": "v1", "tile-zcatalog": "v1", "lss": "v1.5"},
        "products": {
            "root": "dr1/",
            "zcatalog": "dr1/spectro/redux/{specprod}/zcatalog/{version}/zall-pix-{specprod}.fits",
            "tile-zcatalog": "dr1/spectro/redux/{specprod}/zcatalog/{version}/zall-tilecumulative-{specprod}.fits",
            "healpix": "dr1/spectro/redux/{specprod}/healpix/{survey}/{program}/{group}/{healpix}/",
            "tile-cumulative": "dr1/spectro/redux/{specprod}/tiles/cumulative/{tileid}/{night}/",
            "tile-pernight": "dr1/spectro/redux/{specprod}/tiles/pernight/{tileid}/{night}/",
            "lss": "dr1/survey/catalogs/dr1/LSS/{specprod}/LSScats/{version}/",
            "mocks": "dr1/survey/catalogs/dr1/mocks/",
            "vac": "dr1/vac/dr1/",
        },
    },
    "edr": {
        "specprod": "fuji",
        # EDR is Survey Validation only: there is no main survey, so no default.
        "default_survey": None,
        "surveys": ["cmx", "special", "sv1", "sv2", "sv3"],
        "versions": {"zcatalog": "v1.0", "tile-zcatalog": "v1.0", "lss": "v2.0"},
        "products": {
            "root": "edr/",
            # Redshift VAC: the recommended catalog for EDR science.
            "zcatalog": "edr/vac/edr/zcat/{specprod}/{version}/zall-pix-edr-vac.fits",
            "tile-zcatalog": "edr/vac/edr/zcat/{specprod}/{version}/zall-tilecumulative-edr-vac.fits",
            # The original pipeline catalog (no version directory).
            "zcatalog-original": "edr/spectro/redux/{specprod}/zcatalog/zall-pix-{specprod}.fits",
            "healpix": "edr/spectro/redux/{specprod}/healpix/{survey}/{program}/{group}/{healpix}/",
            "tile-cumulative": "edr/spectro/redux/{specprod}/tiles/cumulative/{tileid}/{night}/",
            "tile-pernight": "edr/spectro/redux/{specprod}/tiles/pernight/{tileid}/{night}/",
            "lss": "edr/vac/edr/lss/{version}/",
            "vac": "edr/vac/edr/",
        },
    },
}
PRODUCTS = sorted({p for r in RELEASES.values() for p in r["products"]})


def build_path(args):
    """Return the release-relative path for the parsed arguments."""
    release = RELEASES[args.release]
    template = release["products"].get(args.product)
    if template is None:
        available = ", ".join(sorted(release["products"]))
        raise SystemExit(
            f"product {args.product!r} is not available for {args.release}; choose from {available}"
        )
    if "{healpix}" in template and args.healpix is None:
        raise SystemExit("--healpix is required for healpix paths")
    survey = args.survey or release["default_survey"]
    if "{survey}" in template and survey is None:
        raise SystemExit(f"--survey is required for {args.release} healpix paths (e.g. sv1, sv3)")
    if "{survey}" in template and survey not in release["surveys"]:
        raise SystemExit(f"--survey {survey} has no healpix data in {args.release}; "
                         f"choose from {', '.join(release['surveys'])}")
    if "{tileid}" in template and (args.tileid is None or args.night is None):
        raise SystemExit("--tileid and --night are required for tile paths")
    return template.format(
        specprod=args.specprod or release["specprod"],
        version=args.version or release["versions"].get(args.product, ""),
        survey=survey,
        program=args.program,
        group=(args.healpix // 100) if args.healpix is not None else "",
        healpix=args.healpix,
        tileid=args.tileid,
        night=args.night,
    )


def build_parser():
    """Create the command-line parser."""
    parser = argparse.ArgumentParser(
        description=__doc__.split("\n")[0],
        epilog="Products by release: "
        + "; ".join(f"{r}: {', '.join(sorted(v['products']))}" for r, v in RELEASES.items()),
    )
    parser.add_argument("product", choices=PRODUCTS)
    parser.add_argument(
        "--release", choices=sorted(RELEASES), required=True,
        help="Public release. Required: ask the user rather than assuming one.",
    )
    parser.add_argument("--nersc", action="store_true", help=f"Print the NERSC path under {NERSC_ROOT} instead of a URL.")
    parser.add_argument("--specprod", help="Override the spectroscopic production (default: iron for dr1, fuji for edr).")
    parser.add_argument("--version", help="Override the catalog version, e.g. v1, v1.5, v2.0.")
    parser.add_argument(
        "--survey", choices=["cmx", "main", "sv1", "sv2", "sv3", "special"],
        help="Survey for healpix paths (default: main for dr1; required for edr, which has no main survey).",
    )
    parser.add_argument("--program", default="dark", choices=["dark", "bright", "backup", "other"])
    parser.add_argument("--healpix", type=nonnegative_int)
    parser.add_argument("--tileid", type=nonnegative_int)
    parser.add_argument("--night", type=nonnegative_int, help="LASTNIGHT (cumulative) or NIGHT (pernight).")
    return parser


def main(argv=None):
    """Print the requested public DESI URL or NERSC path."""
    args = build_parser().parse_args(argv)
    root = NERSC_ROOT if args.nersc else HTTPS_ROOT
    print(f"{root}/{build_path(args)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
