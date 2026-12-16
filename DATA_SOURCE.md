# Data source and reuse

The processed data in `data/processed/` are the selected 12 regions, 48 SEM views, and 12 approximate reference masks derived from the public high-chromium cast iron dataset. The images and masks were cropped to 1024 × 1024 pixels for this benchmark.

Original dataset: Björn-Ivo Bachmann, Marie Stiefel, Martin Müller, and Frank Thomas Mücklich, *A Systematically Designed Open-Access SEM Dataset and Robustness Benchmark for Machine Learning-Based Microstructure Segmentation: A High-Chromium Cast Iron Case Study*, Zenodo v1, DOI [10.5281/zenodo.21931379](https://doi.org/10.5281/zenodo.21931379). Dataset license: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data license is separate from any code license.

The evaluation task and protocol are in [DL4EM/michack3-reliable-sem](https://github.com/DL4EM/michack3-reliable-sem). The `archive/` directory preserves two distinct earlier audit packages. Results and figures here are exploratory; the main 10/5 routing threshold was chosen after inspecting this dataset, and the current risk score is not calibrated for abstention.
