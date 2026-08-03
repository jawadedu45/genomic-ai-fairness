"""
build_population_datasets.py

Builds population-matched regulatory variant datasets by combining:
  - GTEx v8 Whole Blood significant eQTLs (ground-truth regulatory variants)
  - 1000 Genomes 30x GRCh38 high-coverage genotypes (population-specific)

For a chosen chromosome, this script:
  1. Downloads and parses GTEx significant variant-gene pairs
  2. Extracts unique variant positions and builds a BED file
  3. Downloads the matching 1000 Genomes chromosome VCF
  4. Downloads the 1000 Genomes sample/population panel
  5. Builds per-superpopulation sample lists (default: SAS, AFR, EUR)
  6. Extracts population-specific genotypes at the eQTL positions

Usage:
    python build_population_datasets.py --chrom chr22 --tissue Whole_Blood

Requirements:
    - bcftools (network + index capable build, e.g. via conda-forge/bioconda)
    - pandas
    - wget / curl available on PATH

Output:
    data/processed/<chrom>_<POP>.vcf.gz   (+ .tbi index) for each population
    data/processed/<chrom>_eqtl_positions.bed
    data/processed/population_panel.txt
"""

import argparse
import os
import subprocess
import sys
import tarfile

import pandas as pd

GTEX_TAR_URL = (
    "https://storage.googleapis.com/adult-gtex/bulk-qtl/v8/"
    "single-tissue-cis-qtl/GTEx_Analysis_v8_eQTL.tar"
)
PANEL_URL = (
    "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/"
    "1000G_2504_high_coverage/20130606_g1k_3202_samples_ped_population.txt"
)
VCF_URL_TEMPLATE = (
    "https://ftp.1000genomes.ebi.ac.uk/vol1/ftp/data_collections/"
    "1000G_2504_high_coverage/working/20201028_3202_phased/"
    "CCDG_14151_B01_GRM_WGS_2020-08-05_{chrom}.filtered.shapeit2-duohmm-phased.vcf.gz"
)

DEFAULT_POPULATIONS = ["SAS", "AFR", "EUR"]


def run(cmd):
    """Run a shell command, streaming output, and raise on failure."""
    print(f"$ {cmd}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        sys.exit(f"Command failed (exit {result.returncode}): {cmd}")


def download(url, out_path):
    if os.path.exists(out_path):
        print(f"Already exists, skipping download: {out_path}")
        return
    run(f'wget -O "{out_path}" "{url}"')


def get_gtex_signif_file(tissue, work_dir):
    """Download the GTEx eQTL tar (once) and extract just the requested tissue file."""
    tar_path = os.path.join(work_dir, "GTEx_Analysis_v8_eQTL.tar")
    inner_path = f"GTEx_Analysis_v8_eQTL/{tissue}.v8.signif_variant_gene_pairs.txt.gz"
    extracted_path = os.path.join(work_dir, inner_path)

    if os.path.exists(extracted_path):
        print(f"Already extracted: {extracted_path}")
        return extracted_path

    download(GTEX_TAR_URL, tar_path)

    print(f"Extracting {inner_path} ...")
    with tarfile.open(tar_path) as tar:
        tar.extract(inner_path, path=work_dir)

    # Remove the large tar; we only need the one tissue file.
    os.remove(tar_path)
    return extracted_path


def build_eqtl_bed(signif_file, chrom, out_bed):
    """Parse GTEx variant_id column, filter to one chromosome, write a BED of unique positions."""
    print(f"Loading GTEx eQTL file: {signif_file}")
    eqtls = pd.read_csv(signif_file, sep="\t", compression="gzip")

    split_cols = eqtls["variant_id"].str.split("_", expand=True)
    eqtls["chrom"] = split_cols[0]
    eqtls["pos"] = split_cols[1].astype(int)

    chrom_eqtls = eqtls[eqtls["chrom"] == chrom].copy()
    print(f"{chrom}: {len(chrom_eqtls)} eQTL variant-gene rows")

    unique_positions = chrom_eqtls[["chrom", "pos"]].drop_duplicates()
    print(f"{chrom}: {len(unique_positions)} unique variant positions")

    bed = unique_positions.copy()
    bed["start"] = bed["pos"] - 1
    bed["end"] = bed["pos"]
    bed[["chrom", "start", "end"]].to_csv(out_bed, sep="\t", index=False, header=False)
    print(f"Saved BED: {out_bed}")
    return len(unique_positions)


def build_population_sample_lists(panel_path, populations, out_dir):
    panel = pd.read_csv(panel_path, sep=r"\s+")
    sample_files = {}
    for pop in populations:
        ids = panel[panel["Superpopulation"] == pop]["SampleID"]
        out_path = os.path.join(out_dir, f"{pop}_samples.txt")
        ids.to_csv(out_path, index=False, header=False)
        print(f"{pop}: {len(ids)} samples -> {out_path}")
        sample_files[pop] = out_path
    return sample_files


def extract_population_vcf(chrom_vcf, bed_path, sample_file, out_vcf):
    run(f'bcftools view -R "{bed_path}" -S "{sample_file}" "{chrom_vcf}" -O z -o "{out_vcf}"')
    run(f'bcftools index -t "{out_vcf}"')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--chrom", default="chr22", help="Chromosome to process (e.g. chr22)")
    parser.add_argument("--tissue", default="Whole_Blood", help="GTEx tissue name")
    parser.add_argument(
        "--populations",
        nargs="+",
        default=DEFAULT_POPULATIONS,
        help="1000 Genomes superpopulations to compare",
    )
    parser.add_argument("--work-dir", default="data/raw", help="Scratch/download directory")
    parser.add_argument("--out-dir", default="data/processed", help="Output directory")
    args = parser.parse_args()

    os.makedirs(args.work_dir, exist_ok=True)
    os.makedirs(args.out_dir, exist_ok=True)

    # 1. GTEx eQTLs
    signif_file = get_gtex_signif_file(args.tissue, args.work_dir)

    # 2. Build BED of unique eQTL positions for the chosen chromosome
    bed_path = os.path.join(args.out_dir, f"{args.chrom}_eqtl_positions.bed")
    build_eqtl_bed(signif_file, args.chrom, bed_path)

    # 3. Download the matching 1000 Genomes chromosome VCF
    chrom_vcf = os.path.join(args.work_dir, f"{args.chrom}_full.vcf.gz")
    vcf_url = VCF_URL_TEMPLATE.format(chrom=args.chrom)
    download(vcf_url, chrom_vcf)
    run(f'bcftools index -t "{chrom_vcf}"')

    # 4. Download the population panel
    panel_path = os.path.join(args.work_dir, "population_panel.txt")
    download(PANEL_URL, panel_path)

    # 5. Build per-population sample lists
    sample_files = build_population_sample_lists(panel_path, args.populations, args.out_dir)

    # 6. Extract population-specific genotypes at the eQTL positions
    for pop, sample_file in sample_files.items():
        out_vcf = os.path.join(args.out_dir, f"{args.chrom}_{pop}.vcf.gz")
        print(f"\nBuilding {pop} dataset -> {out_vcf}")
        extract_population_vcf(chrom_vcf, bed_path, sample_file, out_vcf)

    print("\nDone. Population-matched datasets are in:", args.out_dir)


if __name__ == "__main__":
    main()
