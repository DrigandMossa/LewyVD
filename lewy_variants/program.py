"""The genes the Lewy designer uses, and what the variant comparison can and cannot do with them."""

from typing import Dict


def genes() -> Dict[str, str]:
    """Human genes in the designer's target list, keyed by their current symbol."""
    from lewy_vector_designer import GENES
    names = ("SNCA", "LRRK2", "GBA1", "TFEB", "LAMP2A", "SCARB2", "PRKN", "BECN1", "VPS35", "NFE2L2", "HSPA8",
             "DNAJB6", "BAG3", "STUB1", "HSPB1", "PLK2", "GDNF", "NRTN", "CDNF", "BDNF", "DDC")
    out: Dict[str, str] = {}
    for key in names:
        if key in GENES:
            # LAMP2A is one splice form of the gene LAMP2; a VCF names the gene.
            out["LAMP2" if key == "LAMP2A" else key] = "designer target" + (" (LAMP2A is an isoform)" if key == "LAMP2A" else "")
    if "GBA1" in out:
        out["GBA"] = "GBA1, under its older symbol"
    return out


CLOSING = ("\nWhat this does for a design: the designer builds a vector from a chosen target and strategy, and a "
           "VCF does not change either choice. Use the differences listed above to decide which gene to address "
           "(for example a GBA1 or LRRK2 variant that is only in the affected sample, or inherited). "
           "LRRK2 has a coding sequence far too large for AAV, whatever the VCF shows.")
