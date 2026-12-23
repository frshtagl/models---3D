export const sources=[
 ['guide','Histology Guide · MH 151','https://histologyguide.com/slideview/MH-151-thyroid/13-slide-1.html'],
 ['leeds','University of Leeds · Thyroid','https://histology.leeds.ac.uk/home/glandular/thyroid/'],
 ['duke','Duke University · Endocrine histology','https://histology.oit.duke.edu/NormalBody/Endocrine/Endocrine.html'],
 ['indiana','Indiana University · Endocrine lab','https://vmicro.iusm.iu.edu/hs_vm/docs/lab13_4.htm'],
 ['endotext','Endotext · Thyroid hormone synthesis and secretion','https://www.ncbi.nlm.nih.gov/books/NBK285550/']
];
export const slides=[
 {id:'low',title:'Follicular architecture',mag:'40× source magnification',file:'assets/low.jpg',ref:'46560660225',desc:'Survey the gland: numerous rounded and irregular follicular profiles with eosinophilic luminal colloid.',spots:[[56,60,'Colloid','Homogeneous eosinophilic content within the follicle.']]},
 {id:'high',title:'Follicular lining',mag:'100× source magnification',file:'assets/high.jpg',ref:'47435785522',desc:'Inspect the follicular wall and the intervening connective tissue. Cell heights vary between follicles.',spots:[[74.6,22.1,'Colloid','Thyroglobulin-rich material stored in the follicular lumen.'],[69.5,18,'Follicular epithelium','The cellular rim surrounding a follicular lumen.'],[65,33,'Interfollicular tissue','Connective tissue between the follicles contains small vessels and stromal cells.']]},
 {id:'scallop',title:'Scalloped colloid',mag:'100× source magnification',file:'assets/scallop.jpg',ref:'47435785862',desc:'Irregular scalloped edges of colloid may reflect reabsorption. Morphology alone does not establish a patient diagnosis.',spots:[]}
];
export function imageSource(s){return 'https://commons.wikimedia.org/wiki/File:'+ (s.id==='scallop'?'Scalloped_Colloid_in_Follicles_of_the_Human_Thyroid_Gland':'Follicular_Arrangement_of_the_Human_Thyroid_Gland')+'_('+s.ref+').jpg'}
export const concepts=[
 ['follicles','Follicles','Round or oval profiles are sections through three-dimensional follicles. Each is lined by a single layer of follicular epithelial cells.','leeds'],
 ['colloid','Colloid','The extracellular lumen contains thyroglobulin-rich colloid, providing a reservoir for thyroid hormone precursors.','leeds'],
 ['follicular','Follicular cells','These epithelial cells synthesize T3 and T4. Cell height may vary with functional state.','duke'],
 ['c-cells','C cells','Parafollicular cells secrete calcitonin. They generally do not contact the follicular lumen and cannot always be confidently distinguished on routine H&E.','duke'],
 ['vessels','Vascular stroma','Delicate connective tissue between follicles supports a rich capillary supply; the gland has a connective tissue capsule.','indiana'],
 ['activity','Functional activity','Taller follicular epithelium and irregular colloid margins can suggest increased activity; one microscopic feature alone is not diagnostic.','leeds'],
 ['parathyroid','Differential','Parathyroid lacks colloid-filled follicles and instead has solid arrangements of endocrine cells.','duke']
];
export const synthesis=[
 ['blood','Vascular side','Iodide arrives in systemic blood and is taken up at the vascular-facing surface of a follicular cell.','endotext'],
 ['nis','Basolateral uptake','The sodium–iodide symporter (NIS) transports iodide into the follicular cell using the sodium gradient.','endotext'],
 ['apex','Apical membrane','Iodide exits toward the colloid. Thyroid peroxidase (TPO) acts at the apical surface with hydrogen peroxide.','endotext'],
 ['organification','Colloid reactions','Iodine is attached to tyrosine sites on thyroglobulin; coupling of iodinated residues produces hormone within the protein.','endotext'],
 ['storage','Extracellular storage','Hormone-containing thyroglobulin remains available in the follicular lumen until needed.','endotext'],
 ['retrieval','Endocytosis and processing','At the apical surface, follicular cells retrieve thyroglobulin; lysosomal digestion liberates thyroid hormone.','endotext'],
 ['release','Endocrine release','Free T3 and T4 leave the follicular cell toward blood. Pituitary TSH regulates the synthesis and release pathway.','endotext']
];
export const maps=[
 {id:'architecture',title:'Microscopic architecture',center:'THYROID FOLLICLE',summary:'Identify the components and connect every tissue region to its function.',nodes:concepts,flow:false},
 {id:'synthesis',title:'Hormone synthesis & polarity',center:'BLOOD → FOLLICLE → BLOOD',summary:'Follow how a polarized follicular cell uses two surfaces and an extracellular reservoir.',nodes:synthesis,flow:true}
];
export const questions=[
 ['t01','What is the characteristic architectural unit of normal thyroid?',['Acinus with an excretory duct','Colloid-filled follicle','Islet of endocrine cells','Solid cords without lumina'],1,'Follicles with a single epithelial lining and colloid-filled lumen distinguish thyroid.','leeds'],
 ['t02','The major protein in thyroid colloid is:',['Collagen I','Albumin','Thyroglobulin','Calcitonin'],2,'Colloid contains thyroglobulin, the precursor and storage matrix for thyroid hormone synthesis.','leeds'],
 ['t03','Which cell type produces T3 and T4?',['Follicular epithelial cells','Parafollicular cells','Endothelial cells','Fibroblasts'],0,'Follicular cells synthesize thyroid hormones; C cells produce calcitonin.','duke'],
 ['t04','Parafollicular cells principally secrete:',['Thyroxine','Parathyroid hormone','TSH','Calcitonin'],3,'Calcitonin is the characteristic secretion of parafollicular C cells.','duke'],
 ['t05','A typical follicular lining in a routine thyroid section is:',['Stratified squamous','Simple cuboidal','Transitional','Pseudostratified ciliated'],1,'The follicular lining is generally simple cuboidal, with cell height varying by functional state.','leeds'],
 ['t06','Where are thyroid hormone precursors stored extracellularly?',['Nucleus of the C cell','Blood vessel lumen','Follicular colloid','Capsular connective tissue'],2,'The colloid-filled follicular lumen is the distinctive extracellular storage compartment.','leeds'],
 ['t07','Which finding most strongly favors parathyroid rather than thyroid?',['Numerous eosinophilic colloid-filled follicles','Single epithelial layer enclosing a lumen','Scalloped colloid','Solid endocrine cell arrangements without thyroid follicles'],3,'Parathyroid consists of endocrine cell arrangements rather than colloid-containing follicles.','duke'],
 ['t08','What is the most defensible statement about scalloped colloid?',['It alone establishes Graves disease','It may reflect colloid reabsorption','It identifies every C cell','It proves a malignant lesion'],1,'Scalloping can suggest reabsorptive activity, but clinical context is necessary to diagnose disease.','leeds'],
 ['t09','Which feature supports rapid endocrine secretion into circulation?',['Abundant interfollicular capillaries','Stratified luminal epithelium','Long excretory ducts','A keratinized surface'],0,'A rich capillary supply in the interfollicular stroma supports endocrine transport.','indiana'],
 ['t10','Which statement about C cells in routine H&E is most accurate?',['They always form the follicular lumen','They are directly visible as a unique color in all sections','They can be difficult to identify confidently without special staining','They are the source of thyroglobulin-rich colloid'],2,'Routine H&E does not reliably identify every C cell; avoid claiming certainty from morphology alone.','duke'],
 ['t11','A follicular cell takes iodide from blood through which membrane region?',['Luminal surface only','Basolateral membrane','Nuclear envelope','Lysosomal membrane'],1,'The basolateral sodium–iodide symporter takes iodide from the vascular side.','endotext',['The apical surface faces colloid and supports luminal transfer.','Correct: blood-facing uptake is basolateral.','Nuclear pores are not the thyroid iodide uptake route.','Lysosomes process retrieved thyroglobulin, rather than acquire blood iodide.']],
 ['t12','Thyroid peroxidase primarily participates in hormone synthesis at which site?',['Apical cell–colloid interface','Capillary endothelium','Fibrous thyroid capsule','Parafollicular cell granules'],0,'Apical TPO promotes oxidation and iodination during hormone synthesis.','endotext',['Correct: TPO operates at the luminal interface.','Capillary endothelium enables exchange, not the characteristic TPO reaction.','The capsule is supportive connective tissue.','C cells have a different endocrine product: calcitonin.']],
 ['t13','What substrate receives iodine during organification?',['Plasma albumin','Collagen fibers','Tyrosine residues on thyroglobulin','Calcitonin in secretory granules'],2,'Iodination takes place at tyrosyl sites in thyroglobulin, the major luminal precursor protein.','endotext',['Albumin is not the follicular organification substrate.','Collagen provides connective tissue support.','Correct: iodinated thyroglobulin provides the sites for hormone formation.','Calcitonin is a peptide secreted by C cells.']],
 ['t14','Which process makes stored thyroid hormone available for release from thyroglobulin?',['Formation of a keratinized duct','Exocytosis of unchanged thyroglobulin into the trachea','Destruction of the thyroid capsule','Retrieval of colloid followed by lysosomal proteolysis'],3,'The apical pole retrieves thyroglobulin, which is degraded to free its hormone products.','endotext',['The thyroid lacks excretory ducts.','Thyroid hormone enters blood, not an airway.','Capsular destruction is unrelated to physiologic hormone secretion.','Correct: endocytosis and processing release hormone from the storage protein.']],
 ['t15','In a low-power section, broad connective tissue partitions extending inward from the gland surface represent:',['Colloid spaces','Septal extensions of the capsule','Follicular epithelial folds','C-cell granules'],1,'Capsular septa divide thyroid tissue into irregular lobules.','indiana',['Colloid occupies intrafollicular spaces, not connective tissue partitions.','Correct: septa extend from the connective tissue capsule.','Epithelial folds are part of individual follicle linings.','Secretory granules are microscopic intracellular structures, not septa.']],
 ['t16','An H&E section shows relatively small follicles, taller epithelial cells and less colloid. Which interpretation is best?',['The morphology is consistent with greater follicular activity; correlate with other findings','The gland must be malignant','All follicular cells have become C cells','The tissue is definitely normal parathyroid'],0,'Relative cell height and colloid amount can reflect functional state but do not establish a disease diagnosis by themselves.','leeds',['Correct: the features are compatible with an active state.','This morphology alone does not establish malignancy.','C cells and follicular cells have distinct functional identities.','Parathyroid does not possess typical colloid-filled follicles.']],
 ['t17','What pituitary hormone directly regulates thyroid follicular synthesis and secretion?',['ACTH','Growth hormone','TSH','Prolactin'],2,'Thyrotropin (TSH) coordinates many steps of thyroid hormone formation and secretion.','endotext',['ACTH primarily regulates the adrenal cortex.','Growth hormone is not the principal direct thyroid regulator.','Correct: TSH stimulates thyroid follicular activity.','Prolactin is chiefly associated with milk production.']],
 ['t18','Which change normally stimulates calcitonin release from C cells?',['Lowered blood oxygen','Rise in circulating calcium','Increased colloid viscosity alone','A drop in circulating calcium'],1,'Calcitonin secretion responds to increased circulating calcium.','leeds',['Oxygen is not the principal regulatory signal specified here.','Correct: calcium elevation stimulates C-cell secretion.','Colloid is a follicular storage compartment, not the main calcitonin signal.','Decreased calcium is instead a major stimulus for PTH secretion.']]
];
export const recall=[
 ['What is the thyroid architectural unit?','A follicle: a single epithelial lining surrounding a colloid-filled lumen.'],
 ['Name the main colloid protein.','Thyroglobulin.'],
 ['Which cells produce T3/T4?','Follicular epithelial cells.'],
 ['Which cells produce calcitonin?','Parafollicular C cells.'],
 ['How can you distinguish thyroid from parathyroid at low power?','Thyroid has colloid-filled follicles; parathyroid lacks them.'],
 ['What does an irregular scalloped colloid border suggest?','Possible colloid reabsorption; not a standalone diagnosis.'],
 ['Which cell surface contains NIS?','Basolateral surface of the follicular cell, toward blood.'],
 ['Where does TPO participate in hormone synthesis?','At the apical, colloid-facing surface.'],
 ['How is thyroid hormone released from the stored precursor?','Colloid is retrieved by follicular cells and thyroglobulin is processed in lysosomes to release T3/T4.'],
 ['What separates thyroid lobules?','Connective tissue septa extending from the capsule.']
];
