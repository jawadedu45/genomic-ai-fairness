# Does Genomic AI Work Equally Well for Everyone? Evaluating Regulatory Variant-Effect Prediction Across Underrepresented Human Populations

# Abstract

Genomic language models are increasingly used to predict the effects
of genetic variants, but are validated almost entirely on
European-ancestry data. We tested whether Nucleotide Transformer, a
pretrained genomic language model, shows disparities in zero-shot
regulatory variant-effect scoring across African, South Asian, and
European populations, using 32,456 chromosome 22 Whole Blood eQTLs
from GTEx and population genotypes from 1000 Genomes. We found no
significant difference in model effect scores between African- and
European-specific variants (p=0.92), and only a non-significant trend
toward lower scores for South Asian-specific variants (p=0.078, small
sample). Neither genetic distance from the European reference
population nor variant rarity explained variation in model scores. A
minimal fine-tuning test on South Asian-specific variants did not
produce targeted improvement; instead, it uniformly degraded model
sensitivity across both South Asian and European control variants,
consistent with catastrophic forgetting rather than genuine bias
correction. These findings suggest that simple population-frequency
disparities, of the kind documented in polygenic risk scores, are not
straightforwardly present in this genomic language model on the tested
chromosome and tissue, and that naive low-cost fine-tuning is not a
reliable mitigation strategy where disparities do exist. Broader
testing across chromosomes, tissues, and model architectures is needed
to establish whether these findings generalize.
-e 
---

# Introduction

Deep learning models that predict the functional effect of genetic
variants — genomic language models such as Nucleotide Transformer,
DNABERT-2, Enformer, and HyenaDNA — are increasingly proposed as tools
for interpreting human genomes: flagging disease-causing variants,
predicting gene expression changes, and prioritizing regulatory
mutations for further study. These models are trained and validated
almost entirely on data dominated by European-ancestry individuals: the
human reference genome itself, ClinVar, GTEx, and the UK Biobank all
skew heavily European. South Asian, African, Middle Eastern, Southeast
Asian, and Indigenous populations — the clear majority of humanity —
are drastically underrepresented in the data underlying these tools.

This creates a real, largely unexamined risk: genomic language models
may be systematically less accurate for non-European individuals,
echoing documented harms already seen in other areas of genomic
medicine, such as polygenic risk scores performing far worse in
non-European populations. Comparatively little published work
specifically stress-tests sequence-based genomic language models, as
opposed to older GWAS-based tools, for this kind of population
disparity. This gap is directly relevant to whether genomic AI tools
are safe to deploy globally as-is, or require population-aware
correction before clinical use — including in South Asia and other
historically understudied regions.

In this study, we evaluate whether Nucleotide Transformer, a
pretrained genomic language model, shows disparities in zero-shot
regulatory variant-effect scoring across three human super-populations
(African, South Asian, and European), using population-matched eQTL
variants from GTEx and 1000 Genomes as ground truth. We further
investigate whether any observed disparity is explained by genetic
distance from the reference population or by variant rarity, and test
whether a small amount of population-specific fine-tuning can
inexpensively correct any disparity found.

-e 
---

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
-e 
---

# Discussion

We evaluated a pretrained genomic language model's zero-shot
variant-effect scoring across three human populations on chromosome 22
Whole Blood eQTLs. Contrary to our initial hypothesis, we did not find
strong evidence of systematic bias against African-ancestry variants,
and only a modest, statistically inconclusive trend for South
Asian-ancestry variants. Neither genetic distance from the European
reference population nor variant rarity explained variation in the
model's effect scores.

These null results are informative rather than a failure of the study
design. They suggest that, at least for this model, this tissue, and
this chromosome, simple population-frequency-based disparities are not
present in the way that has been documented for polygenic risk scores.
This distinction matters: genomic language models learn directly from
DNA sequence rather than from population-specific association
statistics, which may make them less susceptible to the kind of
transferability failure seen in GWAS-derived tools. This is a
meaningful, testable difference between model classes that merits
further investigation across additional chromosomes, tissues, and
models before drawing broad conclusions about genomic AI fairness.

Our mitigation test produced a clearer and more cautionary finding.
Fine-tuning on a very small set of South Asian-specific variants (n=44)
did not produce targeted improvement in the model's handling of South
Asian variants; instead, it degraded the model's discriminative
sensitivity broadly, affecting an unrelated European control set
identically. This is consistent with catastrophic forgetting, a
well-documented failure mode when fine-tuning large models on very
small, narrow datasets. Practically, this suggests that naive,
low-cost fine-tuning is not a viable strategy for correcting
population-specific gaps in genomic language models, even where such
gaps exist — a caution relevant to any group considering quick
patches to deployed genomic AI tools.

## Limitations

This study has several limitations that constrain the generality of
its conclusions. First, analysis was restricted to a single chromosome
(chr22) and a single GTEx tissue (Whole Blood); disparities may exist
on other chromosomes or in other tissues not tested here. Second, the
South Asian-specific variant sample was small (n=44 for
population-specific comparison, n=218 for the held-out fine-tuning
test), limiting statistical power for that population in particular.
Third, we evaluated only one genomic language model (Nucleotide
Transformer, 500M parameter variant); other architectures may behave
differently. Fourth, our fine-tuning test used a deliberately minimal
setup (44 examples, 3 epochs) to test a "cheap fix" hypothesis; a
properly resourced fine-tuning effort with substantially more data and
careful hyperparameter selection might yield different, more targeted
results. Finally, population labels are based on 1000 Genomes
super-population groupings, which are broad genetic ancestry
categories rather than self-identified ethnicity, and may not capture
finer-grained population structure relevant to real-world clinical
deployment.

## Future work

Extending this analysis across all chromosomes and additional GTEx
tissues would clarify whether the modest South Asian trend observed
here strengthens, weakens, or remains inconclusive with a larger
sample. Testing additional genomic language models would establish
whether these findings are specific to Nucleotide Transformer or
generalize across model architectures. A properly resourced mitigation
study — using substantially more population-specific training data,
careful learning-rate tuning, and rigorous held-out evaluation — is
needed to determine whether genomic language models can be corrected
for population-specific gaps at all, and if so, at what cost.

---

