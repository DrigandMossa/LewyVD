"""Command line for the VCF comparison. Runs without tkinter, so it works on a server."""

import argparse
import os
import sys
from typing import List, Optional

from . import gene_report, run_comparison, write_gene_files
from .program import CLOSING, genes


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="lewy_vector_designer.py",
        description="With no options the design window opens. With --vcf the program compares the healthy "
                    "and the affected sample of one patient in the genes it uses, writes a report, and exits.")
    p.add_argument("--vcf", default="", metavar="FILE",
                   help="VCF (plain or .gz): a two-sample file with a healthy and an affected sample, or one sample")
    p.add_argument("--normal-vcf", default="", metavar="FILE", help="healthy-sample VCF, when it is a separate file")
    p.add_argument("--normal-sample", default="", help="name of the healthy sample column")
    p.add_argument("--affected-sample", "--tumor-sample", "--tumour-sample", dest="affected_sample", default="",
                   help="name of the affected-sample column")
    p.add_argument("--vcf-filtered", action="store_true", help="also use sites that did not PASS the caller's filters")
    p.add_argument("--min-depth", type=int, default=10,
                   help="reads needed in the healthy sample to call a variant absent there (default: 10)")
    p.add_argument("--out", default=".", metavar="DIR", help="folder for the report files (default: here)")
    return p


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.vcf:
        print("Error: this needs --vcf FILE. Run with no options to open the design window.", file=sys.stderr)
        return 2
    try:
        wanted = genes()
        comp = run_comparison(args.vcf, wanted, args.normal_vcf, args.normal_sample, args.affected_sample,
                              args.vcf_filtered, args.min_depth)
        stem = comp.tumor or os.path.splitext(os.path.basename(args.vcf))[0]
        files = write_gene_files(comp, wanted, args.out, stem, CLOSING)
    except (ValueError, OSError) as exc:
        print("Error: %s" % exc, file=sys.stderr)
        return 2
    print(gene_report(comp, wanted, CLOSING))
    print("Files written:\n  " + "\n  ".join(files))
    return 0
