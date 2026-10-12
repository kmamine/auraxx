# Test photo provenance

150 real photos (every 13th image, regularly sampled for pose variety —
not cherry-picked) from **AFLW2000-3D**, a research dataset of the first
2000 images from AFLW (Annotated Facial Landmarks in the Wild) with fitted
3D face annotations, built by Xiangyu Zhu et al. Each `imageNNNNN.jpg` is
paired with the original `imageNNNNN.mat` (68 3D ground-truth landmarks +
fitted pose parameters) — kept alongside the photos for potential
calibration verification (comparing our own MediaPipe-based extraction
against these ground-truth landmarks), not required to just run the
pipeline.

- Dataset page: http://www.cbsr.ia.ac.cn/users/xiangyuzhu/projects/3DDFA/main.htm
- Direct source used: http://www.cbsr.ia.ac.cn/users/xiangyuzhu/projects/3DDFA/Database/AFLW2000-3D.zip
- Built on AFLW: https://lrs.icg.tugraz.at/research/aflw/

**Unlike `sfhq-sample/` (synthetic, MIT-licensed, no real people), these
are real, identifiable people** — AFLW's source photos, scraped from
Flickr for academic face-alignment research. No explicit redistribution
license is published alongside AFLW2000-3D; it's used here under the
same norms as other academic CV research datasets (development/testing
only). Per an explicit project-owner decision, this repository is
currently a portfolio/skills-demonstration project, not a commercial
product being shipped to customers — license strictness was relaxed for
that reason specifically. **Revisit this dataset choice before any
commercial use or public redistribution of the repository** — do not
ship these images, and do not treat this NOTICE as clearing that bar for
a different, commercial context.

Why this dataset and not the frontal-only `sfhq-sample/`: SPEC.md's ear
shape (1.6), chin projection (1.7), and nose profile (1.8) variables
need actual pose/profile variation to test and calibrate against — no
synthetic, permissively-licensed, easily-downloadable dataset with real
profile angles could be found (see the architecture plan / CLAUDE.md's
Phase 2 notes for what was checked and ruled out: DigiFace-1M is
non-commercial-only *and* turned out to be 112×112 frontal-only
face-recognition crops even where checked directly; SFHQ's diffusion-
generated part was also checked directly and is frontal-only too).
