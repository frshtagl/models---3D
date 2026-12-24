# HistoLab · Thyroid
A responsive, Apple-inspired histology LMS prototype. No dependencies. Node 22+.
Includes six deep-study reading units (24 teaching sections with sources, objectives, reasoning checks and separate local unit progress), three actual H&E micrographs, zoom/pan/landmarks (including keyboard navigation), external Histology Guide MH 151, nine guided comparison micrographs linked to University of Utah WebPath, four interactive maps (including an original sectional follicular polarity diagram), 58 source-linked MCQs (all with option-by-option rationales, selectable topic sets, persistent focus review, per-question bookmarks, and missed-question retries), a 20-question shuffled mock exam (8 structure, 6 function, 6 clinical; saved draft, flagging, explicit submission and topic-level/option-level review), six real-image practical spotter stations (18 marks, locally self-assessed), twenty-five spaced-recall cards, dark/light modes, always-visible seven-section mobile navigation, a seven-lesson Listening Studio (21 original transcript sections, local device voice selection, speed controls, pause/resume and copyable transcripts), and a Gemini-ready tutor. Learning progress is browser-local. Per-question tracking begins at v0.11; older best scores are retained. Correcting a missed question removes it from the persistent missed queue; bookmarks remain until explicitly removed. This is not a multi-user gradebook, clinical diagnostic tool, or calibrated microscope.

The Listening Studio never starts playback automatically and only makes English voices that the browser marks local available. If your device has no local voice, transcripts remain fully readable; no generated recordings or external audio service are required. Listening review progress is browser-local.

## Run
```sh
npm run build
npm test
npm start
```
Open http://127.0.0.1:8787. For Gemini, create a key on your own Google AI Studio account (https://aistudio.google.com/app/apikey) and configure **server-side** GEMINI_API_KEY as an environment variable in a private runtime. A local environment file may be loaded with `node --env-file=.env server.mjs`; never commit it or distribute it. The optional GEMINI_MODEL override selects an available text model. Provider limits, charges and processing terms apply. With no key, the app offers a clearly labeled curated helper; no API calls occur. The end-to-end live key test requires an owner-supplied secret. Only run the key-enabled service on loopback or with a private/authenticated deployment, not a public server. Per-instance rate limiting is not a global billing control. The worker and loopback server cap incoming request bodies at 4 KiB; invalid questions are rejected before contacting Gemini.

## Scientific and image sources
- [Dom et al. human embryonic thyroid transcriptomics](https://pmc.ncbi.nlm.nih.gov/articles/PMC8270686/) (conception-based age convention); [Johansson et al. C-cell lineage evidence](https://pubmed.ncbi.nlm.nih.gov/26395490/) (direct mouse lineage tracing); [human fetal thyroid morphometry](https://pubmed.ncbi.nlm.nih.gov/1504461/); [ectopic thyroid histopathology](https://pmc.ncbi.nlm.nih.gov/articles/PMC5822907/); [Endotext fetal maturation](https://www.ncbi.nlm.nih.gov/books/NBK279032/).
- [Histology Guide, MH 151](https://histologyguide.com/slideview/MH-151-thyroid/13-slide-1.html)
- [University of Leeds](https://histology.leeds.ac.uk/home/glandular/thyroid/)
- [Duke University](https://histology.oit.duke.edu/NormalBody/Endocrine/Endocrine.html)
- [Indiana University](https://vmicro.iusm.iu.edu/hs_vm/docs/lab13_4.htm)
- [Endotext: Thyroid hormone synthesis and secretion](https://www.ncbi.nlm.nih.gov/books/NBK285550/)
- [Endotext: Graves disease](https://www.ncbi.nlm.nih.gov/books/NBK285567/), [Hashimoto thyroiditis](https://www.ncbi.nlm.nih.gov/books/NBK285557/), [Subacute thyroiditis](https://www.ncbi.nlm.nih.gov/books/NBK285553/)
- [WHO thyroid tumor classification 2022 update](https://pmc.ncbi.nlm.nih.gov/articles/PMC9633223/) and [thyroid FNA, Endotext](https://www.ncbi.nlm.nih.gov/books/NBK285544/)
- [WebPath endocrine pathology](https://webpath.med.utah.edu/ENDOHTML/ENDOIDX.html) (linked examples; no external pathology images copied)
- [Educational Case: developmental neck masses](https://pmc.ncbi.nlm.nih.gov/articles/PMC6876162/)
- [Endotext: thyroid microanatomy](https://www.ncbi.nlm.nih.gov/books/NBK285554/), [The Spectrum of Endocrine Pathology](https://pmc.ncbi.nlm.nih.gov/articles/PMC10024030/), and [thyroid immunohistochemistry](https://pmc.ncbi.nlm.nih.gov/articles/PMC10266214/)
- [Gemini API](https://ai.google.dev/gemini-api/docs/text-generation)
- Real H&E images: Berkshire Community College Bioscience Image Library, CC0 1.0. Resized, not otherwise modified. Source pages linked inside the app.
  - https://commons.wikimedia.org/wiki/File:Follicular_Arrangement_of_the_Human_Thyroid_Gland_(46560660225).jpg
  - https://commons.wikimedia.org/wiki/File:Follicular_Arrangement_of_the_Human_Thyroid_Gland_(47435785522).jpg
  - https://commons.wikimedia.org/wiki/File:Scalloped_Colloid_in_Follicles_of_the_Human_Thyroid_Gland_(47435785862).jpg

The original-image magnifications are not calibrated display magnifications. C cells are not labeled as definitively identifiable in routine H&E. Abnormal functional activity is a teaching correlation, not diagnosis.

## Portability and roadmap
The entire app is contained in this folder. A later standalone repository can copy its contents without depending on the 3D model library. Preserve the asset credits above, package scripts, the worker and server, and the browser-storage key `histolab.v1` when moving. Private hosting configuration and API secrets must stay out of public source. Browser-local progress belongs to the current site origin; changing only the Git repository does not change the origin, but moving to a new hostname does not automatically transfer progress.

Mock exam drafts and last completed attempts are saved on the current device. Only explicit submission records answered items in personalized practice; blanks reduce the exam score but are not recorded as attempts. Mock best is separate from full-bank best.

Next priorities: deeper histology reading and microscopy practice, richer branching diagrams, accessible review tools, and offline-friendly study resources. Use source-reviewed educational content and verify mobile and desktop interactions before each release.
