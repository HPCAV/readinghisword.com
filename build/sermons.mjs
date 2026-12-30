// Classic sermons hub (Dick, Dec 6, 2026): /sermons/ in every interface language, linking each preacher's index
// in the Study Tools (/study/sermons/…). The sermons themselves are built and uploaded with the Study Tools.
// To add a preacher: add an entry here once their pages are live under /study/sermons/.
// Every language's hub is wholly in that language (Dick, Dec 17, 2026): the names, dates and blurbs of these
// English-language preachers in each language are in preachers-i18n.json (keep <cite> titles in the original).
import { readFileSync } from 'node:fs';
export const PREACHERS = [
  { id: 'spurgeon', name: 'Charles Haddon Spurgeon', years: '1834–1892', href: '/study/sermons/', count: 3538,
    blurb: 'The “Prince of Preachers”, pastor of the Metropolitan Tabernacle in London. His sermons from <cite>The New Park Street Pulpit</cite> and <cite>The Metropolitan Tabernacle Pulpit</cite>; 1,257 are here in the wording of the original printing, and the rest open at the Christian Classics Ethereal Library.' },
  { id: 'maclaren', name: 'Alexander Maclaren', years: '1826–1910', href: '/study/sermons/maclaren.html', count: 1396,
    blurb: 'Baptist preacher of Manchester. Sermons and expositions from his <cite>Expositions of Holy Scripture</cite>, covering the whole Bible.' },
  { id: 'whitefield', name: 'George Whitefield', years: '1714–1770', href: '/study/sermons/whitefield.html', count: 59,
    blurb: 'Evangelist of the Great Awakening. Sermons from volumes 5 and 6 of his <cite>Works</cite> (1772), in their original wording.' },
  { id: 'wesley', name: 'John Wesley', years: '1703–1791', href: '/study/sermons/wesley.html', count: 48,
    blurb: 'The <cite>Sermons on Several Occasions</cite> from volumes 1–3 of his <cite>Works</cite> (1771), the edition Wesley himself prepared.' },
  { id: 'moody', name: 'D. L. Moody', years: '1837–1899', href: '/study/sermons/moody.html', count: 63,
    blurb: 'American evangelist of Chicago. Sermons and addresses from eight of his books, among them <cite>Wondrous Love</cite>, <cite>The Way to God</cite> and <cite>Weighed and Wanting</cite>.' },
  { id: 'mcheyne', name: 'Robert Murray M’Cheyne', years: '1813–1843', href: '/study/sermons/mcheyne.html', count: 107,
    blurb: 'Church of Scotland minister of St Peter’s, Dundee. Sermons and lectures from his <cite>Memoir and Remains</cite> (1848) and <cite>Additional Remains</cite> (1849), read from scans of those printings.' },
  { id: 'ryle', name: 'J. C. Ryle', years: '1816–1900', href: '/study/sermons/ryle.html', count: 111,
    blurb: 'Evangelical Bishop of Liverpool. Sermons and papers from six of his books, 1867–1900, among them <cite>Holiness</cite>, <cite>Old Paths</cite> and <cite>Practical Religion</cite>.' },
  { id: 'chrysostom', name: 'John Chrysostom', years: 'c. 347–407', href: '/study/sermons/chrysostom.html', count: 299,
    blurb: 'Archbishop of Constantinople. Verse-by-verse homilies on Matthew, John, Acts, Romans and Hebrews, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1888–1890).' },
  { id: 'augustine', name: 'Augustine of Hippo', years: '354–430', href: '/study/sermons/augustine.html', count: 97,
    more: { idx: 'augustine-letters', href: '/study/sermons/augustine-letters.html', count: 159, kind: 'letters' },
    blurb: 'Bishop of Hippo. Ninety-seven sermons on lessons from the Gospels, his <cite>Sermons on Selected Lessons of the New Testament</cite>, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1888).' },
  // Early-church letters and writings (Dick, Dec 18, 2026), listed after the preachers under their own heading on every hub.
  // kind: 'letters' or 'writings' (their counts aren't called sermons); idx: the index's file name when it isn't the id
  // (its localized copy is /study/sermons/<dir>/<idx>-en.html).
  { id: 'clement', name: "Clement of Rome", years: "died c. 100", href: '/study/sermons/clement.html', count: 2, kind: 'writings',
    blurb: "A leader of the church at Rome at the end of the first century. The letter of the Roman church to the church at Corinth that bears his name (about A.D. 96), and the early sermon long called his “Second Epistle”, in the <cite>Ante-Nicene Fathers</cite> translation." },
  { id: 'ignatius-antioch', name: "Ignatius of Antioch", years: "died c. 110", href: '/study/sermons/ignatius-antioch.html', count: 7, kind: 'letters',
    blurb: "Bishop of Antioch in Syria. The seven letters he wrote while being taken to Rome to die for his faith, in the shorter Greek form, in the <cite>Ante-Nicene Fathers</cite> translation." },
  { id: 'polycarp', name: "Polycarp of Smyrna", years: "c. 69–155", href: '/study/sermons/polycarp.html', count: 2, kind: 'writings',
    blurb: "Bishop of Smyrna, who had been taught by apostles. His letter to the Philippians, and the letter of the church at Smyrna on his martyrdom, in the <cite>Ante-Nicene Fathers</cite> translation." },
  { id: 'barnabas', name: "The Epistle of Barnabas", years: "c. 70–135", href: '/study/sermons/barnabas.html', count: 1, kind: 'letters',
    blurb: "An early Christian letter by an unknown writer, long ascribed to Paul’s companion Barnabas, that reads the Old Testament as a book about Christ. In the <cite>Ante-Nicene Fathers</cite> translation." },
  { id: 'diognetus', name: "The Epistle to Diognetus", years: "2nd century", href: '/study/sermons/diognetus.html', count: 1, kind: 'letters',
    blurb: "An anonymous early defense of the Christian faith, written to an inquirer named Diognetus. In the <cite>Ante-Nicene Fathers</cite> translation." },
  { id: 'cyprian', name: "Cyprian of Carthage", years: "c. 200–258", href: '/study/sermons/cyprian-letters.html', count: 82, kind: 'letters', idx: 'cyprian-letters',
    blurb: "Bishop of Carthage in North Africa, who died a martyr. His letters from the persecution under Decius and the controversies that followed, with letters written to him, in the <cite>Ante-Nicene Fathers</cite> translation (1886)." },
  { id: 'athanasius', name: "Athanasius of Alexandria", years: "c. 296–373", href: '/study/sermons/athanasius-letters.html', count: 48, kind: 'letters', idx: 'athanasius-letters',
    blurb: "Bishop of Alexandria and defender of the Nicene faith. His Festal (Easter) Letters to the churches of Egypt and his personal letters, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1892)." },
  { id: 'basil', name: "Basil of Caesarea", years: "c. 330–379", href: '/study/sermons/basil-letters.html', count: 324, kind: 'letters', idx: 'basil-letters',
    blurb: "Bishop of Caesarea in Cappadocia, called Basil the Great. His letters, with letters written to him, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1895)." },
  { id: 'ambrose', name: "Ambrose of Milan", years: "c. 339–397", href: '/study/sermons/ambrose-letters.html', count: 14, kind: 'letters', idx: 'ambrose-letters',
    blurb: "Bishop of Milan, who baptized Augustine. A selection of his letters, on the Altar of Victory, the basilicas of Milan and the emperor Theodosius, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1896)." },
  { id: 'jerome', name: "Jerome", years: "c. 347–420", href: '/study/sermons/jerome-letters.html', count: 98, kind: 'letters', idx: 'jerome-letters',
    blurb: "Scholar and translator of the Bible into Latin, who lived at Bethlehem. His letters, with letters written to him, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1893)." },
  { id: 'leo', name: "Leo the Great", years: "died 461", href: '/study/sermons/leo-letters.html', count: 73, kind: 'letters', idx: 'leo-letters',
    blurb: "Bishop of Rome, whose letter on the person of Christ, his Tome, was received by the Council of Chalcedon. A selection of his letters, with letters written to him, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1895)." },
  { id: 'gregory', name: "Gregory the Great", years: "c. 540–604", href: '/study/sermons/gregory-letters.html', count: 419, kind: 'letters', idx: 'gregory-letters',
    blurb: "Bishop of Rome, who sent the mission to the English. A selection of his letters from the Register, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1895–1898)." },
];

/** Names, dates and blurbs of the preachers above in every other interface language: { <code>: { <id>: { name, years, blurb } } }. */
export const PREACHERS_I18N = JSON.parse(readFileSync(new URL('./preachers-i18n.json', import.meta.url), 'utf8'));

/** The hub's words for the early-church letters and writings, per language (English in 'en'): counts, heading, the link to
    Augustine's letters, "About the author". */
export const WRITINGS_UI = JSON.parse(readFileSync(new URL('./writings-i18n.json', import.meta.url), 'utf8'));

/** Sermons translated from English, per language (live at /study/sermons/<dir>/<id>.html): { <code>: { <id>: count } }. */
// Spurgeon counts: 93 each, plus helper-AI pack2 sermons (Nos. 432–984) published Dec 20, 2026: 100 in Korean, 60 in Hindi, 46 in Tamil and Telugu.
const SPURGEON_TR = { hi: 293, ta: 293, te: 293, ko: 293 };
export const TRANSLATED = Object.fromEntries(['hi', 'ta', 'te', 'ko'].map((c) => [c,
  { spurgeon: SPURGEON_TR[c], maclaren: 5, whitefield: 5, wesley: 5, moody: 5, mcheyne: 5, ryle: 5, chrysostom: 5, augustine: 5 }]));
// Spanish (all 133 of the set) and Arabic (85 Spurgeon so far) translated by helper AIs, published Dec 20, 2026.
TRANSLATED.es = { spurgeon: 93, maclaren: 5, whitefield: 5, wesley: 5, moody: 5, mcheyne: 5, ryle: 5, chrysostom: 5, augustine: 5 };
TRANSLATED.ar = { spurgeon: 193, maclaren: 5, whitefield: 5, wesley: 5, moody: 5, mcheyne: 5, ryle: 5, chrysostom: 5, augustine: 5 };
TRANSLATED.ug = { spurgeon: 93, maclaren: 5, whitefield: 5, wesley: 5, moody: 5, mcheyne: 5, ryle: 5, chrysostom: 5, augustine: 5 };
// Eleven more languages, all 133 of the set, published Dec 25, 2026; Russian, Ukrainian and Chinese Dec 27.
for (const c of ['am', 'bn', 'de', 'fr', 'ha', 'ht', 'it', 'ln', 'nl', 'pl', 'pt', 'pt-PT', 'ru', 'uk', 'zh', 'zh-TW', 'sw', 'vi', 'tl', 'yo', 'my']) TRANSLATED[c] = { ...TRANSLATED.es };

/** Preachers who preached in another site language (Dick, Dec 17, 2026), listed first (by date of birth) on the hubs of the languages in `in`,
    in that language. Their indexes and sermons are in the Study Tools (/study/sermons/<id>.html), their bios at
    /study/preachers/<dir>/<id>.html, with `bio` naming the dir; portraits at /study/preachers/<id>-portrait.jpg like the others. Counts as on the live indexes; yearsEn: the dates on the English hub where they need words. */
export const NATIVE = [
  { id: 'constantino', years: 'c. 1502–1559', count: 6, bio: 'es', in: {
    es: { name: 'Constantino Ponce de la Fuente', blurb: 'Predicador del emperador Carlos V y canónigo magistral de Sevilla, del círculo evangélico sevillano; murió en las cárceles de la Inquisición. Los seis sermones de su <cite>Exposición del primer salmo de David</cite> (Sevilla, 1546), uno por cada versículo.' } } },
  { id: 'alonso-cabrera', years: 'c. 1549–1598', count: 79, bio: 'es', in: {
    es: { name: 'Fray Alonso de Cabrera', blurb: 'Dominico y predicador del rey Felipe II, contado entre los mayores predicadores españoles de su siglo. Sus <cite>Consideraciones</cite> sobre los Evangelios de la Cuaresma, del Adviento y de los domingos después de la Epifanía, y otros sermones.' } } },
  { id: 'vieira', years: '1608–1697', count: 4, bio: 'pt', in: {
    pt: { name: 'Padre António Vieira', blurb: 'Jesuíta, missionário no Brasil e pregador na Bahia, em Lisboa, no Maranhão e em Roma, cujos <cite>Sermões</cite> se contam entre os clássicos da prosa portuguesa. Sermões da edição de Lisboa de 1854–1858, na ortografia dessa edição.' },
    'pt-PT': { name: 'Padre António Vieira', blurb: 'Jesuíta, missionário no Brasil e pregador na Baía, em Lisboa, no Maranhão e em Roma, cujos <cite>Sermões</cite> se contam entre os clássicos da prosa portuguesa. Sermões da edição de Lisboa de 1854–1858, na ortografia dessa edição.' } } },
  { id: 'simonton', years: '1833–1867', count: 22, bio: 'pt', in: {
    pt: { name: 'Ashbel Green Simonton', blurb: 'Missionário presbiteriano norte-americano, fundador e primeiro pastor da Igreja Evangélica Presbiteriana do Rio de Janeiro. Sermões pregados no Rio de 1861 a 1867, dos <cite>Sermões escolhidos</cite> (1869).' },
    'pt-PT': { name: 'Ashbel Green Simonton', blurb: 'Missionário presbiteriano norte-americano, fundador e primeiro pastor da Igreja Evangélica Presbiteriana do Rio de Janeiro. Sermões pregados no Rio de 1861 a 1867, dos <cite>Sermões escolhidos</cite> (1869).' } } },
  { id: 'bossuet', years: '1627–1704', count: 11, bio: 'fr', in: {
    fr: { name: 'Jacques-Bénigne Bossuet', blurb: 'Évêque de Meaux, le plus célèbre prédicateur de la France du XVII<sup>e</sup> siècle, dont les oraisons funèbres sont des classiques de la prose française. Sermons et oraisons funèbres, d’après les textes du projet Gutenberg, de Wikisource et de dvarim.fr.' } } },
  { id: 'massillon', years: '1663–1742', count: 3, bio: 'fr', in: {
    fr: { name: 'Jean-Baptiste Massillon', blurb: 'Prêtre de l’Oratoire, prédicateur de la cour de Louis XIV et du <cite>Petit Carême</cite> devant Louis XV, puis évêque de Clermont. Trois discours, d’après les éditions de 1826 et de 1848.' } } },
  { id: 'saurin', years: '1677–1730', count: 2, bio: 'fr', in: {
    fr: { name: 'Jacques Saurin', blurb: 'Pasteur de l’Église wallonne de La Haye, réfugié huguenot et le plus célèbre prédicateur protestant de langue française de son temps. Deux sermons sur le délai de la conversion, d’après le tome I de ses <cite>Sermons</cite> (1708).' } } },
  { id: 'monod', years: '1802–1856', count: 32, bio: 'fr', in: {
    fr: { name: 'Adolphe Monod', blurb: 'Pasteur de l’Église réformée de Paris, le grand prédicateur du Réveil en France. Deux sermons de 1828, ses cinq discours sur saint Paul (1851) et les vingt-cinq <cite>Adieux</cite> adressés de son lit de malade en 1855–1856.' } } },
  { id: 'hmonod', years: '1814–1881', count: 33, bio: 'fr', in: {
    fr: { name: 'Horace Monod', blurb: 'Pasteur de l’Église réformée à Marseille, où il prêcha une quarantaine d’années, et frère cadet d’Adolphe Monod. Trente-trois sermons de la première et de la troisième série de ses <cite>Sermons</cite> (Toulouse, 1853).' } } },
  { id: 'luther', years: '1483–1546', count: 96, bio: 'de', in: {
    de: { name: 'Martin Luther', blurb: 'Der Reformator, Professor in Wittenberg und Übersetzer der Bibel ins Deutsche. Predigten aus seinen Postillen und einzelne Sermone.' } } },
  { id: 'melle', years: '1659–1743', count: 1, bio: 'de', in: {
    de: { name: 'Jacob von Melle', blurb: 'Lutherischer Hauptpastor an St. Marien in Lübeck und Geschichtsschreiber der Stadt.' } } },
  { id: 'harms', years: '1778–1855', count: 51, bio: 'de', in: {
    de: { name: 'Claus Harms', blurb: 'Lutherischer Prediger und Propst in Kiel, dessen 95 Thesen von 1817 die lutherische Erneuerung anstießen. Predigten aus seiner Postille und seinem Nachlass.' } } },
  { id: 'brandt', years: '1790–1857', count: 2, bio: 'de', in: {
    de: { name: 'Christian Philipp Heinrich Brandt', blurb: 'Lutherischer Pfarrer und Dekan in Bayern, Gründer des Pfarrwaisenhauses in Windsbach und Herausgeber vieler Predigtbücher.' } } },
  { id: 'krummacher', years: '1796–1868', count: 205, bio: 'de', in: {
    de: { name: 'Friedrich Wilhelm Krummacher', blurb: 'Reformierter Prediger der Erweckungsbewegung in Elberfeld, Berlin und Potsdam, Verfasser von <cite>Elias der Thisbiter</cite>.' } } },
  { id: 'hofacker', years: '1798–1828', count: 103, bio: 'de', in: {
    de: { name: 'Ludwig Hofacker', blurb: 'Der württembergische Erweckungsprediger, an der Leonhardskirche in Stuttgart und in Rielingshausen. Predigten aus seinem Predigtbuch für alle Sonn-, Fest- und Feiertage, nebst Bußtagspredigten und Grabreden.' } } },
  { id: 'kohlbruegge', years: '1803–1875', count: 87, bio: 'de', in: {
    de: { name: 'Hermann Friedrich Kohlbrügge', blurb: 'Reformierter Pastor der niederländisch-reformierten Gemeinde in Elberfeld, der die Rechtfertigung des Gottlosen predigte.' } } },
  { id: 'whofacker', years: '1805–1848', count: 54, bio: 'de', in: {
    de: { name: 'Wilhelm Hofacker', blurb: 'Lutherischer Diakonus an der Leonhardskirche in Stuttgart, Bruder Ludwig Hofackers. Predigten für die Sonn- und Festtage des Kirchenjahres.' } } },
  { id: 'kapff', years: '1805–1879', count: 62, bio: 'de', in: {
    de: { name: 'Sixtus Carl von Kapff', blurb: 'Lutherischer Prediger des württembergischen Pietismus, Pfarrer in Korntal, später Prälat in Stuttgart. Aus seinen <cite>Achtzig Predigten über die alten Episteln</cite>.' } } },
  { id: 'loehe', years: '1808–1872', count: 199, bio: 'de', in: {
    de: { name: 'Wilhelm Löhe', blurb: 'Lutherischer Pfarrer in Neuendettelsau, der Seelsorger für die deutschen Auswanderer in Nordamerika und Diakonissen ausbildete. Predigten aus seiner <cite>Evangelien-Postille</cite> und <cite>Epistel-Postille</cite>, den Nürnberger Predigten von St. Aegydien und weiteren Sammlungen.' } } },
  { id: 'lharms', years: '1808–1865', count: 100, bio: 'de', in: {
    de: { name: 'Ludwig (Louis) Harms', blurb: 'Lutherischer Pfarrer in Hermannsburg und Gründer der Hermannsburger Mission. Evangelien- und Epistelpredigten.' } } },
  { id: 'staehlin', years: '1823–1897', count: 7, bio: 'de', in: {
    de: { name: 'Adolf von Stählin', blurb: 'Lutherischer Pfarrer und später Präsident des Oberkonsistoriums der evangelisch-lutherischen Kirche in Bayern.' } } },
  { id: 'deinzer', years: '1842–1897', count: 2, bio: 'de', in: {
    de: { name: 'Johannes Deinzer', blurb: 'Lutherischer Pfarrer, Vikar Wilhelm Löhes und Inspektor der Missionsanstalt Neuendettelsau.' } } },
  { id: 'bezzel', years: '1861–1917', count: 85, bio: 'de', in: {
    de: { name: 'Hermann von Bezzel', blurb: 'Lutherischer Theologe, Rektor der Diakonissenanstalt Neuendettelsau und Präsident des Oberkonsistoriums in Bayern. Predigten und Katechismuspredigten.' } } },
  { id: 'rudolf', years: 'tätig 1913', yearsEn: 'fl. 1913', count: 1, bio: 'de', in: {
    de: { name: 'Johannes Rudolf', blurb: 'Evangelischer Pfarrer in Rosbach an der Sieg; seine Abschiedspredigt von 1913.' } } },
  { id: 'lodensteyn', years: '1620–1677', count: 24, bio: 'nl', in: {
    nl: { name: 'Jodocus van Lodensteyn', blurb: 'Predikant en dichter te Utrecht, een van de leidende figuren van de Nadere Reformatie.' } } },
  { id: 'mees', years: '1631–1694', count: 1, bio: 'nl', in: {
    nl: { name: 'Gregorius Mees', blurb: 'Predikant te Rotterdam; zijn preek over Jesaja 43:2 na een ongeluk op de Maas (1680).' } } },
  { id: 'koelman', years: '1632–1695', count: 2, bio: 'nl', in: {
    nl: { name: 'Jacobus Koelman', blurb: 'Predikant te Sluis, rondtrekkend prediker en vertaler van Engelse puriteinse werken.' } } },
  { id: 'brakel', years: '1635–1711', count: 9, bio: 'nl', in: {
    nl: { name: 'Wilhelmus à Brakel', blurb: 'Predikant in Friesland en te Rotterdam, schrijver van <cite>De Redelijke Godsdienst</cite>.' } } },
  { id: 'fludvangiffen', years: '1653–1701', count: 1, bio: 'nl', in: {
    nl: { name: 'David Flud van Giffen', blurb: 'Predikant met coccejaanse sympathieën; zijn preek over Psalm 8:10 te Leeuwarden (1680).' } } },
  { id: 'hellenbroek', years: '1658–1731', count: 17, bio: 'nl', in: {
    nl: { name: 'Abraham Hellenbroek', blurb: 'Predikant te Rotterdam, schrijver van het catechisatieboekje <cite>Voorbeeld der Goddelijke Waarheden</cite>.' } } },
  { id: 'immens', years: '1664–1720', count: 3, bio: 'nl', in: {
    nl: { name: 'Petrus Immens', blurb: 'Predikant te Middelburg, schrijver van <cite>De godvruchtige avondmaalganger</cite>.' } } },
  { id: 'smytegelt', years: '1665–1739', count: 213, bio: 'nl', in: {
    nl: { name: 'Bernardus Smytegelt', blurb: 'Predikant te Middelburg, een van de meest geliefde predikers van de Nadere Reformatie.' } } },
  { id: 'mobachius', years: '1699–1790', count: 2, bio: 'nl', in: {
    nl: { name: 'Joachim Mobachius', blurb: 'Predikant; schreef over de staat van een uitverkorene en over de bekering van de Joden.' } } },
  { id: 'lis', years: '18e eeuw', yearsEn: '18th century', count: 21, bio: 'nl', in: {
    nl: { name: 'Hendrik van Lis', blurb: 'Prediker te Rotterdam; oefeningen over teksten uit het Oude en Nieuwe Testament (1758, 1765).' } } },
  { id: 'bruinings', years: '1704–1749', count: 15, bio: 'nl', in: {
    nl: { name: 'David Bruinings', blurb: 'Predikant; zestien lijdenspreken, <cite>De Leeuw uit de stam van Juda als een Lam ter slachting geleid</cite> (1755).' } } },
  { id: 'groe', years: '1705–1784', count: 108, bio: 'nl', in: {
    nl: { name: 'Theodorus van der Groe', blurb: 'Predikant te Kralingen, een van de laatste grote stemmen van de Nadere Reformatie.' } } },
  { id: 'comrie', years: '1706–1774', count: 14, bio: 'nl', in: {
    nl: { name: 'Alexander Comrie', blurb: 'In Schotland geboren predikant te Woubrugge, schrijver van <cite>Het ABC des geloofs</cite>.' } } },
  { id: 'curtenius', years: '1716–1789', count: 1, bio: 'nl', in: {
    nl: { name: 'Petrus Curtenius', blurb: 'Predikant te Deventer en Gouda; leerredenen over de Heidelbergse Catechismus.' } } },
  { id: 'antonides', years: '18e eeuw', yearsEn: '18th century', count: 12, bio: 'nl', in: {
    nl: { name: 'Meinardus Antonides', blurb: 'Predikant in Groningen; leerredenen over het lijden, de kruisdood en de begrafenis van Christus.' } } },
  { id: 'groenewegen', years: '18e eeuw', yearsEn: '18th century', count: 12, bio: 'nl', in: {
    nl: { name: 'Johannes Groenewegen', blurb: 'Predikant te Aarlanderveen en Werkendam; veertien preken, na zijn dood uitgegeven.' } } },
  { id: 'avinck', years: 'geb. 1740', yearsEn: 'b. 1740', count: 11, bio: 'nl', in: {
    nl: { name: 'Theodorus Avinck', blurb: 'Schrijver van praktikale verhandelingen (1779–1787) in de strijd over het aanbod van genade.' } } },
  { id: 'palm', years: '1763–1840', count: 5, bio: 'nl', in: {
    nl: { name: 'Johannes Henricus van der Palm', blurb: 'Hervormd predikant, hoogleraar te Leiden en een van de beroemdste kanselredenaars van zijn tijd. Vijf leerredenen uit zijn verzamelde <cite>Redevoeringen, verhandelingen en losse geschriften</cite>.' } } },
  { id: 'beets', years: '1814–1903', count: 12, bio: 'nl', in: {
    nl: { name: 'Nicolaas Beets', blurb: 'Predikant, dichter en schrijver van de <cite>Camera Obscura</cite>. Twaalf preken uit zijn jaren als predikant te Heemstede, in 1845 uitgegeven.' } } },
  { id: 'herwaarden', years: '1815–1855', count: 5, bio: 'nl', in: {
    nl: { name: 'Adrianus van Herwaarden', blurb: 'Hervormd predikant; vier preken met een levensbeschrijving door ds. Pieter Los.' } } },
  { id: 'oosterzee', years: '1817–1882', count: 24, bio: 'nl', in: {
    nl: { name: 'J. J. van Oosterzee', blurb: 'Hervormd predikant te Rotterdam, later hoogleraar in de theologie te Utrecht. Vierentwintig leerredenen uit zijn bundels <cite>Leerredenen</cite> (1846) en <cite>Woorden des levens</cite> (1851).' } } },
  { id: 'kuyper', years: '1837–1920', count: 71, bio: 'nl', in: {
    nl: { name: 'Abraham Kuyper', blurb: 'Predikant, theoloog en staatsman, voorman van de Doleantie en stichter van de Vrije Universiteit. Leerredenen uit zijn predikantsjaren en meditaties uit <cite>Gomer voor den Sabbath</cite>.' } } },
  { id: 'floor', years: '† 1876', yearsEn: 'd. 1876', count: 167, bio: 'nl', in: {
    nl: { name: 'Wulfert Floor', blurb: 'Gereformeerd oefenaar uit Driebergen; zijn <cite>Eenvoudige oefeningen</cite> over één tekst.' } } },
  { id: 'filaret', years: '1782–1867', count: 80, bio: 'ru', in: {
    ru: { name: 'Митрополит Филарет (Дроздов)', blurb: 'Митрополит Московский (Русская православная церковь), чьи слова и речи считаются классикой русской проповеди. Слова и беседы 1811–1830 годов по изданию его «Слов и речей» (Москва, 1873–1885).' } } },
  { id: 'innocent', years: '1800–1857', count: 412, bio: 'ru', in: {
    ru: { name: 'Иннокентий Херсонский', blurb: 'Архиепископ Херсонский и Таврический (Русская православная церковь), ещё при жизни прозванный «русским Златоустом». Слова и беседы на праздники, воскресные дни и посты церковного года.' } } },
  { id: 'ignatius', years: '1807–1867', count: 52, bio: 'ru', in: {
    ru: { name: 'Игнатий (Брянчанинов)', blurb: 'Епископ Кавказский и Черноморский (Русская православная церковь), автор сочинений о молитве и духовной жизни. Поучения из его «Аскетической проповеди».' } } },
  { id: 'kronstadt', years: '1829–1908', count: 535, bio: 'ru', in: {
    ru: { name: 'Иоанн Кронштадтский', blurb: 'Священник Андреевского собора в Кронштадте (Русская православная церковь) более пятидесяти лет, автор дневника «Моя жизнь во Христе». Слова, поучения и беседы на воскресные и праздничные дни.' } } },
  { id: 'liangfa', years: '1789–1855', count: 46, bio: 'zh-tw', bioIn: { zh: 'zh' }, in: {
    'zh-TW': { name: '梁發', blurb: '中國第一位受按立的基督教新教傳道人。收錄他所著《勸世良言》（廣州，1832年）中的講論、解經及論說，保留原書用字及繁體字形。' },
    zh: { name: '梁发', blurb: '中国第一位受按立的基督教新教传道人。收录他所著《劝世良言》（广州，1832年）中的讲论、解经及论说；原文为繁体字，保留原书用字。' } } },
  { id: 'wcmilne', years: '1815–1863', count: 8, bio: 'zh-tw', bioIn: { zh: 'zh' }, in: {
    'zh-TW': { name: '美魏茶', blurb: '倫敦傳道會傳教士，米憐之子，曾參與委辦本中文聖經的翻譯。收錄他直接以中文撰寫的《警惡箴言》（1854年）短篇講章八篇，每篇以一節經文開始。' },
    zh: { name: '美魏茶', blurb: '伦敦传道会传教士，米怜之子，曾参与委办本中文圣经的翻译。收录他直接以中文撰写的《警恶箴言》（1854年）短篇讲章八篇，每篇以一节经文开始；原文为繁体字。' } } },
  { id: 'sung', years: '1901–1944', count: 1, bio: 'zh-tw', bioIn: { zh: 'zh' }, in: {
    'zh-TW': { name: '宋尚節', blurb: '二十世紀中國最著名的奮興佈道家。他親撰的講稿不多，講道多由聽眾記錄刊於教會報刊；此處收錄可自由使用的聽眾錄文一篇。' },
    zh: { name: '宋尚节', blurb: '二十世纪中国最著名的奋兴布道家。他亲撰的讲稿不多，讲道多由听众记录刊于教会报刊；此处收录可自由使用的听众录文一篇（原文为繁体字）。' } } },
  { id: 'ziegenbalg', years: '1682–1719', count: 26, bio: 'ta', in: {
    ta: { name: 'பார்த்தலோமேயு சீகன்பால்கு', blurb: 'தரங்கம்பாடியில் பணியாற்றிய டேனிஷ்–ஹாலே லூத்தரன் மிஷனரி, தமிழில் புதிய ஏற்பாட்டை முதலில் மொழிபெயர்த்தவர். 1708-ல் பனையோலையில் எழுதிய 26 பிரசங்கங்கள்.' } } },
  { id: 'bower', years: '1812–1885', count: 35, bio: 'ta', in: {
    ta: { name: 'என்றி பவர்', blurb: 'தென்னிந்தியாவில் பணியாற்றிய ஆங்கிலிக்கன் (SPG) மிஷனரி, தமிழ் வேதாகமத் திருத்தப் பணியில் பங்கேற்றவர். «பிரசங்க ரத்னாவளி» (சென்னை, 1875) நூலிலிருந்து பிரசங்கங்கள்.' } } },
  { id: 'dibs', years: '1833–1907', count: 8, bio: 'ar', in: {
    ar: { name: 'يوسف الدبس', blurb: 'مطران بيروت الماروني ومؤرّخ، صاحب «تاريخ سورية». ثماني عظات من كتابه المطبوع في بيروت سنة 1880: عظات الصوم الكبير سنة 1875 في الإيمان والنعمة والأسرار وكهنوت المسيح، وعظة عيد القربان (1874).' } } },
  { id: 'osborne', years: 'বঙ্গদেশে 1840–1847', yearsEn: 'fl. 1840–1847', count: 12, bio: 'bn', in: {
    bn: { name: 'জন ফ্রান্সিস অসবর্ন', blurb: 'চার্চ মিশনারি সোসাইটির অ্যাংলিকান মিশনারি, আগরপাড়া ও কলকাতায় কাজ করেছেন। বঙ্গদেশের খ্রীষ্টীয়ানদের জন্য লেখা তাঁর বারোটি উপদেশ, <cite>দ্বাদশ উপদেশ কথা</cite> (কলকাতা, 1845), পুরোনো বানানে।' } } },
  { id: 'galiatovsky', years: 'бл. 1620–1688', yearsEn: 'c. 1620–1688', count: 1, bio: 'uk', in: {
    uk: { name: 'Іоаникій Галятовський', blurb: 'Архімандрит, ректор Києво-Могилянської колегії, автор першого українського підручника гомілетики. Проповідь на свято Покрови з «Ключа разумѣнія» (1659), з сучасним перекладом.' } } },
  { id: 'baranovych', years: '1620–1693', count: 2, bio: 'uk', in: {
    uk: { name: 'Лазар Баранович', blurb: 'Архієпископ Чернігівський, проповідник і поет. Дві проповіді з «Труб словес проповѣдных» (1674), з сучасним перекладом.' } } },
  { id: 'radyvylovsky', years: '† 1688', yearsEn: 'd. 1688', count: 1, bio: 'uk', in: {
    uk: { name: 'Антоній Радивиловський', blurb: 'Ігумен Києво-Миколаївського монастиря, проповідник Києво-Печерської лаври. «Слово часу війни», з сучасним перекладом.' } } },
  { id: 'tuptalo', years: '1651–1709', count: 1, bio: 'uk', in: {
    uk: { name: 'Димитрій Туптало', blurb: 'Святитель Димитрій Ростовський, київський проповідник і укладач «Четьї-Мінеї». Надгробне слово «Пирамис» (1685), з сучасним перекладом.' } } },
  { id: 'bernardino', years: '1380–1444', count: 45, bio: 'it', in: {
    it: { name: 'San Bernardino da Siena', blurb: 'Frate francescano dell’Osservanza e uno dei più grandi predicatori popolari d’Italia. Le quarantacinque <cite>Prediche volgari</cite> tenute in Piazza del Campo a Siena nel 1427, nell’edizione Banchi (1880–1888).' } } },
  { id: 'savonarola', years: '1452–1498', count: 39, bio: 'it', in: {
    it: { name: 'Girolamo Savonarola', blurb: 'Frate domenicano e predicatore a Firenze. Trentanove brani delle sue prediche dalla <cite>Scelta di prediche e scritti</cite> di Villari e Casanova (1898).' } } },
  { id: 'ochino', years: '1487–1564', count: 29, bio: 'it', in: {
    it: { name: 'Bernardino Ochino', blurb: 'Vicario generale dei Cappuccini, poi predicatore protestante (riformato) in esilio. Ventinove prediche e il proemio, dall’edizione Laterza del 1913.' } } },
  { id: 'gavazzi', years: '1809–1889', count: 1, bio: 'it', in: {
    it: { name: 'Alessandro Gavazzi', blurb: 'Ministro evangelico della Chiesa libera italiana, già sacerdote barnabita. Un sermone pronunziato a Venezia nel 1868.' } } },
  { id: 'segneri', years: '1624–1694', count: 38, bio: 'it', in: {
    it: { name: 'Paolo Segneri', blurb: 'Gesuita, predicatore e missionario popolare. Trentotto prediche dal <cite>Quaresimale</cite> (1679), dalle Ceneri al martedì dopo Pasqua, nell’edizione milanese del 1837.' } } },
  { id: 'skarga', years: '1536–1612', count: 8, bio: 'pl', in: {
    pl: { name: 'Piotr Skarga', blurb: 'Jezuita, kaznodzieja nadworny króla Zygmunta III Wazy. Osiem <cite>Kazań sejmowych</cite> (1597) według wydania krakowskiego z 1925 roku.' } } },
  { id: 'wujek', years: '1541–1597', count: 38, bio: 'pl', in: {
    pl: { name: 'Jakub Wujek', blurb: 'Jezuita, tłumacz Biblii. Trzydzieści osiem kazań na niedziele i święta z <cite>Postylli mniejszej</cite> (1579), według wydania warszawskiego z 1909 roku.' } } },
  { id: 'lipinski', years: '1750–1814', count: 1, bio: 'pl', in: {
    pl: { name: 'Augustyn Lipiński', blurb: 'Duchowny diecezjalny, później biskup. Kazanie żałobne wygłoszone w Warszawie w 1788 roku.' } } },
  { id: 'nowakowski', years: '1829–1903', count: 4, bio: 'pl', in: {
    pl: { name: 'o. Wacław z Sulgostowa (Edward Nowakowski)', blurb: 'Kapucyn, kaznodzieja i pisarz religijny. Cztery kazania drukowane w latach 1899–1902.' } } },
  { id: 'michejda', years: '1880–1945', count: 14, bio: 'pl', in: {
    pl: { name: 'Karol Michejda', blurb: 'Luterański duchowny, profesor teologii praktycznej w Warszawie. Czternaście krótkich kazań z tygodnika „Głos Ewangelicki” (1926–1930).' } } },
  { id: 'kahane', years: '1901–1941', count: 4, bio: 'pl', in: {
    pl: { name: 'Jerzy Kahane', blurb: 'Luterański duchowny w Bydgoszczy. Cztery kazania z tygodnika „Głos Ewangelicki” (1929–1930).' } } },
  { id: 'ebursche', years: '1881–1940', count: 2, bio: 'pl', in: {
    pl: { name: 'Edmund Bursche', blurb: 'Luterański duchowny i historyk Kościoła, dziekan Wydziału Teologii Ewangelickiej w Warszawie. Dwa kazania na rozpoczęcie roku akademickiego (1924 i 1925).' } } },
  { id: 'gloeh', years: '1885–1960', count: 2, bio: 'pl', in: {
    pl: { name: 'Feliks Gloeh', blurb: 'Luterański duchowny, redaktor „Głosu Ewangelickiego”, później naczelny kapelan ewangelicki Wojska Polskiego. Dwa kazania (1924–1925).' } } },
  { id: 'suess', years: '1887–1952', count: 1, bio: 'pl', in: {
    pl: { name: 'Adolf Suess', blurb: 'Luterański duchowny, profesor Nowego Testamentu w Warszawie. Kazanie o synu marnotrawnym (1924).' } } },
];
