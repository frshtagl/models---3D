export const sources=[
 ['guide','Histology Guide · MH 151','https://histologyguide.com/slideview/MH-151-thyroid/13-slide-1.html'],
 ['leeds','University of Leeds · Thyroid','https://histology.leeds.ac.uk/home/glandular/thyroid/'],
 ['duke','Duke University · Endocrine histology','https://histology.oit.duke.edu/NormalBody/Endocrine/Endocrine.html'],
 ['indiana','Indiana University · Endocrine lab','https://vmicro.iusm.iu.edu/hs_vm/docs/lab13_4.htm']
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
 ['t10','Which statement about C cells in routine H&E is most accurate?',['They always form the follicular lumen','They are directly visible as a unique color in all sections','They can be difficult to identify confidently without special staining','They are the source of thyroglobulin-rich colloid'],2,'Routine H&E does not reliably identify every C cell; avoid claiming certainty from morphology alone.','duke']
];
export const recall=[
 ['What is the thyroid architectural unit?','A follicle: a single epithelial lining surrounding a colloid-filled lumen.'],
 ['Name the main colloid protein.','Thyroglobulin.'],
 ['Which cells produce T3/T4?','Follicular epithelial cells.'],
 ['Which cells produce calcitonin?','Parafollicular C cells.'],
 ['How can you distinguish thyroid from parathyroid at low power?','Thyroid has colloid-filled follicles; parathyroid lacks them.'],
 ['What does an irregular scalloped colloid border suggest?','Possible colloid reabsorption; not a standalone diagnosis.']
];
