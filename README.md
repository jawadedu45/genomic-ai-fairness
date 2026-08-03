# Does Genomic AI Work Equally Well for Everyone?

Evaluating regulatory variant-effect prediction accuracy of pretrained genomic
language models across underrepresented human populations.

## Overview

Genomic language models (e.g. Nucleotide Transformer, DNABERT-2, Enformer,
HyenaDNA) are increasingly used to predict the functional effect of genetic
variants. These models are validated almost entirely on data dominated by
European-ancestry individuals. This project benchmarks whether prediction
accuracy is systematically lower for non-European populations, using
population-matched regulatory variants from GTEx and 1000 Genomes.

## Data sources

| Purpose | Source |
|---|---|
| Population-labeled variant calls | [1000 Genomes 30x GRCh38 high-coverage](https://www.internationalgenome.org/data) |
| Ground-truth regulatory variants (eQTLs) | [GTEx v8](https://www.gtexportal.org/home/downloads/adult-gtex/qtl) |
| Reference genome | GRCh38 |

## Setup

Requires `bcftools` with network + index support (the default apt build on
some systems lacks this — install via conda-forge/bioconda):

```bash
conda install -c bioconda -c conda-forge bcftools -y
pip install pandas
```

## Usage

```bash
python build_population_datasets.py --chrom chr22 --tissue Whole_Blood
```

This will:
1. Download GTEx significant eQTLs for the chosen tissue
2. Extract unique variant positions for the chosen chromosome
3. Download the matching 1000 Genomes chromosome VCF
4. Download the population panel and build SAS/AFR/EUR sample lists
5. Extract population-specific genotypes at the eQTL positions

Output lands in `data/processed/`:
- `<chrom>_eqtl_positions.bed` — unique eQTL positions used
- `<chrom>_<POP>.vcf.gz` (+ `.tbi`) — population-specific genotypes at those positions
- `SAS_samples.txt`, `AFR_samples.txt`, `EUR_samples.txt` — sample ID lists per population

## Notes on approach

- 1000 Genomes files are indexed and support remote range queries, but at
  scale (tens of thousands of positions) remote seeking became unreliable;
  this script downloads the target chromosome once and queries it locally,
  which is far faster and more stable.
- Only one GTEx tissue file is extracted from the full eQTL tar (which
  bundles all 49 tissues) to avoid an unnecessary ~1.5GB download.

## Status

- [x] Environment and data access confirmed
- [x] Population-matched datasets built (SAS, AFR, EUR — chr22, Whole Blood eQTLs)
- [x] Ancestry/genetic distance metrics (AFR: 0.157, SAS: 0.075 from EUR)
- [x] Zero-shot variant-effect scoring with pretrained genomic LM (32,456 variants scored)
- [x] Disparity analysis across populations (no significant AFR-EUR gap; suggestive SAS trend)
- [x] Root-cause analysis (no correlation with genetic distance or variant rarity)
- [x] Mitigation test (fine-tuning caused general collapse, not targeted correction)
- [x] Results consolidated (figures/, results/final_tables.csv)
- [x] Full paper draft complete (full_paper_draft.md)

## Key findings

- No significant disparity found between AFR-specific and EUR-specific variant scores (p=0.92)
- A modest, not-quite-significant trend toward lower scores for SAS-specific variants (p=0.078, small sample, n=44)
- Neither genetic distance nor variant rarity explains score variation
- Naive fine-tuning on a small SAS-specific set did not produce targeted correction — it degraded model sensitivity broadly, consistent with catastrophic forgetting

## Repository structure

```
build_population_datasets.py   # reproducible data pipeline
full_paper_draft.md            # complete paper (abstract through discussion)
data/processed/                # population-matched variant datasets, distance table
results/final_tables.csv       # consolidated results table
figures/                       # all 6 result figures
```
