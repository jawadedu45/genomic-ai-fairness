# Methods

## Data sources

We evaluated the pretrained genomic language model Nucleotide Transformer
(500M parameters, human-reference variant; InstaDeepAI) on its ability to
score regulatory variant effects across three human super-populations:
African (AFR), South Asian (SAS), and European (EUR).

Regulatory variants were defined as significant expression quantitative
trait loci (eQTLs) from GTEx v8, restricted to the Whole Blood tissue.
Population-specific allele frequencies and genotypes were obtained from
the 1000 Genomes Project 30x high-coverage GRCh38 call set (3,202 samples;
893 AFR, 633 EUR, 601 SAS individuals). Analysis was restricted to
chromosome 22 as an initial proof-of-concept scope, yielding 32,456 unique
eQTL variant positions.

## Reference genome

The GRCh38 chromosome 22 reference sequence was obtained from Ensembl
(release 110).

## Variant-effect scoring

For each eQTL position, we extracted a 101 base-pair window (50bp flanking
each side) of reference sequence centered on the variant. We constructed
a matched pair of sequences: one containing the reference allele, one with
the alternate allele substituted at the center position. Both sequences
were scored by Nucleotide Transformer, computing the mean per-token
log-probability under the model's masked-language-modeling head. The
variant effect score was defined as the absolute difference between the
reference-sequence score and the alternate-sequence score, following
standard zero-shot variant-effect scoring approaches for genomic language
models.

## Population comparisons

For each population pair, we identified "population-specific" variants:
those with allele frequency > 0.10 in one population and < 0.01 in the
comparison population. We compared mean model effect scores between
population-specific variant sets using two-sample t-tests.

## Root-cause analysis

To test whether genetic distance predicts model disparity, we computed
per-variant allele-frequency distance from EUR (|AF_population - AF_EUR|)
for AFR and SAS, and correlated this distance against the model's effect
score using Pearson correlation. To test whether disparity concentrates
in rare variants, we stratified all variants into rare (<1% frequency),
uncommon (1-5%), and common (>5%) categories based on minimum frequency
across the three populations, and compared mean effect scores across
strata.

## Mitigation test (fine-tuning)

We fine-tuned Nucleotide Transformer for 3 epochs (learning rate 1e-5)
on 44 SAS-specific variant sequences (AF_SAS > 0.10, AF_EUR < 0.01) using
a masked-language-modeling objective. To distinguish genuine
population-specific learning from general model degradation, we
evaluated the fine-tuned model on two held-out sets not seen during
fine-tuning: 218 additional SAS-associated variants, and 50 EUR-specific
control variants (AF_EUR > 0.10, AF_AFR < 0.01). Paired t-tests compared
pre- and post-fine-tuning effect scores.

---

# Results

## Genetic distance between populations

Average allele-frequency distance from the EUR reference population was
0.157 for AFR and 0.075 for SAS across the 32,456 chr22 eQTL positions
analyzed — consistent with the well-established out-of-Africa bottleneck,
under which African populations retain substantially more genetic
diversity relative to any single non-African reference than populations
descended from later migrations.

## Population-specific variant scoring

Mean model effect scores did not differ meaningfully between
AFR-specific (n=1,189, mean=1.0948) and EUR-specific (n=834, mean=1.0899)
variants (t=0.10, p=0.92). SAS-specific variants (n=44, mean=0.7951)
showed a lower average effect score than EUR-specific variants, though
this difference did not reach conventional statistical significance
(t=-1.76, p=0.078), and the small SAS-specific sample size on this single
chromosome limits confidence in this trend.

## Root-cause analysis

Genetic distance from EUR showed negligible correlation with model
effect score for both AFR (r=-0.009, p=0.10) and SAS (r=-0.014, p=0.01).
While the SAS correlation reached statistical significance, its
magnitude was negligible, and is attributable to the large sample size
(n=33,120) rather than a meaningful relationship. Variant rarity also
showed no meaningful association with effect score (rare: mean=0.223,
n=4,166; uncommon: mean=0.216, n=5,162; common: mean=0.228, n=21,448).
Together, these results indicate that on chromosome 22 with Whole Blood
eQTLs, neither population genetic distance nor variant rarity explains
variation in the model's effect scores.

## Mitigation test

Fine-tuning on 44 SAS-specific variant sequences substantially reduced
effect scores for held-out SAS variants (0.1815 to 0.0059, paired
t=13.94, p<0.0001). However, an identical reduction was observed for the
EUR control group (0.2625 to 0.0065), indicating that the fine-tuning
procedure produced a general reduction in model discriminative
sensitivity rather than population-specific learning — consistent with
catastrophic forgetting from a very small fine-tuning set. This result
suggests that naively-scaled fine-tuning is not a viable low-cost
mitigation strategy, and that a genuine equity intervention would require
substantially more training data and more careful evaluation against
held-out controls than the minimal test performed here.

[FIGURES: week4_genetic_distance.png, week5_score_distribution.png,
week6_population_comparison.png, week7_distance_vs_effect.png,
week7_rarity_comparison.png, week8_finetuning_comparison.png]

[TABLE: results/final_tables.csv]
