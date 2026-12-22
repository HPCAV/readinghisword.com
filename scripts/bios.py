# Builds the commentator biography pages: demo/commentators/<id>.html and demo/commentators/index.html.
# Hand-written text, public domain (CC0). Run after build.py (it reads data/ to list which books each covers).
import json, re, os, html, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study_header import restyle   # the main site's top bar (Dec 18, 2026)

DEMO = '/home/claude/rhw/demo'
OUT = f'{DEMO}/commentators'
os.makedirs(OUT, exist_ok=True)
meta = json.load(open(f'{DEMO}/data/meta.json'))
BOOKS = meta['books']

def coverage(cid):
    names = []
    for b in BOOKS:
        for ch in range(1, b['chapters'] + 1):
            x = json.load(open(f"{DEMO}/data/{b['slug']}/{ch}.json"))
            it = (x.get('intro') or {}).get(cid, '')
            if it or any((v.get('comm') or {}).get(cid) for v in x['verses']):
                names.append(b['name']); break
    return names

def describe(names):
    ot = [b['name'] for b in BOOKS if b['t'] == 'ot']; nt = [b['name'] for b in BOOKS if b['t'] == 'nt']
    s = set(names)
    if s >= set(ot) and s >= set(nt): return 'every book of the Bible'
    if s == set(nt): return 'every book of the New Testament'
    if s == set(ot): return 'every book of the Old Testament'
    part = []
    for group, label in ((ot, 'Old Testament'), (nt, 'New Testament')):
        have = [n for n in group if n in s]
        if not have: continue
        miss = [n for n in group if n not in s]
        if len(have) == len(group): part.append(f'the whole {label}')
        elif len(miss) <= 3: part.append(f"the {label} except {', '.join(miss)}")
        else: part.append(', '.join(have))
    return ' and '.join(part)

P = lambda *xs: ''.join(f'<p>{x}</p>' for x in xs)

BIOS = [
 dict(id='dick', name='Dick Clark', dates='1981–',
  lede='Sunday School teacher, deacon, attorney, and operator of ReadingHisWord.com.',
  body=P(
   'Dick Clark trusted Christ as his Savior in January 1986, shortly before his fifth birthday. He grew up in Slidell, Louisiana, the oldest of five sons of two New Orleans Baptist Theological Seminary graduates.',
   'At Southview Baptist Church in Lincoln, Nebraska, he served as a deacon, led the safety and security ministry, and taught the adult Sunday School class these outlines come from. His first ministry was playing violin for special music, and for years his family led a monthly worship service at a Lincoln nursing and rehabilitation center. An Eagle Scout, Dick has served as a Cubmaster, Chartered Organization Representative, Troop Committee Chair, and Merit Badge Counselor.',
   'He is a graduate of Auburn University and Suffolk University Law School. He worked as a policy advisor to Nebraska Governor Dave Heineman, served as legal counsel to two committees of the Nebraska Legislature, and practiced criminal defense and firearms law before joining the National Rifle Association as an assistant general counsel in 2026. He co-wrote <cite>Faith Seeking Freedom</cite> (Libertarian Christian Institute, 2026). He and his wife Justina have two sons and a daughter.'),
  facts=[('Tradition', 'Baptist'), ('Work on this site', 'Sunday School lesson outlines, offered as a commentary on every chapter one of them covers'),
         ('Where to read them', '<a href="/">The ReadingHisWord.com library</a>, by series, or by email through a <a href="/subscribe/">reading plan</a>'),
         ('License', 'Public domain (CC0)')],
  photo='dick-clark-family.jpg', cover='Outlines are added automatically as new lessons are written.'),
 dict(id='henry', name='Matthew Henry', dates='1662–1714',
  lede='The most widely read devotional commentary in the English language.',
  body=P(
   'Matthew Henry was born at Broad Oak, on the border of England and Wales, the son of Philip Henry, one of some two thousand ministers ejected from the Church of England by the Act of Uniformity of 1662. He was taught at home by his father, studied law at Gray’s Inn in London, and then turned to the ministry.',
   'Ordained in 1687, he served a Presbyterian (Nonconformist) congregation in Chester for twenty-five years, preaching through the Bible in his Sunday expositions. In 1712 he moved to a congregation at Hackney, near London. He died in 1714 at Nantwich, on a journey back from Chester, at fifty-one.',
   'His <cite>Exposition of the Old and New Testaments</cite> began appearing in 1708. Henry finished Genesis through Acts himself; after his death, a group of Nonconformist ministers completed Romans through Revelation, working from his notes and following his method. It is warm, practical and devotional rather than technical: he draws out what each passage teaches about God and how the reader should live. George Whitefield read it on his knees, and Charles Spurgeon urged every minister to read it through at least once.'),
  facts=[('Tradition', 'English Presbyterian (Nonconformist)'), ('Work on this site', '<cite>Exposition of the Old and New Testaments</cite> (the complete, unabridged edition)'), ('License', 'Public domain')]),
 dict(id='jfb', name='Jamieson, Fausset & Brown', dates='1871',
  lede='A compact verse-by-verse commentary by three British ministers, combining careful attention to the text with evangelical conviction.',
  body=P(
   '<strong>Robert Jamieson</strong> (1802–1880) was a minister of the Church of Scotland, for many years at St. Paul’s parish in Glasgow, and was elected moderator of its General Assembly. He wrote on Genesis through Esther.',
   '<strong>Andrew Robert Fausset</strong> (1821–1910) was born in Ireland, educated at Trinity College, Dublin, and served as a Church of England rector in York. A classical scholar, he wrote on Job through Malachi and on 1 Corinthians through Revelation.',
   '<strong>David Brown</strong> (1803–1897) joined the Free Church of Scotland at its founding in 1843 and became principal of its college in Aberdeen. He wrote on the Gospels, Acts and Romans.',
   'Their <cite>Commentary, Critical and Explanatory, on the Whole Bible</cite> condensed a larger six-volume work into a form a pastor or teacher could keep at hand. Its notes are short, explain words and phrases, and point readers to parallel passages. It remains one of the most consulted older commentaries.'),
  facts=[('Tradition', 'Scottish Presbyterian and Anglican'), ('Work on this site', '<cite>Commentary, Critical and Explanatory, on the Whole Bible</cite> (1871)'), ('License', 'Public domain')]),
 dict(id='clarke', name='Adam Clarke', dates='c. 1760–1832',
  lede='Methodist scholar whose commentary took him some forty years to write.',
  body=P(
   'Adam Clarke was born in County Londonderry, in the north of Ireland. Converted under Methodist preaching, he was sent by John Wesley to Wesley’s school at Kingswood and in 1782 appointed a traveling preacher. He served circuits across Britain and the Channel Islands and was three times elected president of the Wesleyan Methodist Conference.',
   'Largely self-taught, Clarke became one of the leading linguists of his day, reading Hebrew, Greek, Syriac, Arabic and other languages. He worked on oriental manuscripts for the British government and supported the British and Foreign Bible Society.',
   'His <cite>Commentary on the Holy Scriptures</cite> appeared in eight volumes from 1810 to 1826. It is learned and wide-ranging, drawing on ancient languages, history and the natural sciences, and it reflects Wesleyan, Arminian theology. Clarke died of cholera in London in 1832.'),
  facts=[('Tradition', 'Wesleyan Methodist'), ('Work on this site', '<cite>Commentary on the Holy Scriptures</cite> (1810–1826)'), ('License', 'Public domain')]),
 dict(id='gill', name='John Gill', dates='1697–1771',
  lede='Baptist pastor and Hebrew scholar, the first to write a verse-by-verse commentary on the whole Bible.',
  body=P(
   'John Gill was born in Kettering, Northamptonshire. Barred from university as a Dissenter, he taught himself Latin, Greek and Hebrew, and later became one of the best English scholars of rabbinic literature, including the Targums, the Talmud and the medieval Jewish commentators.',
   'In 1720 he became pastor of a Particular Baptist church in Southwark, London, and served it for more than fifty years until his death. The same congregation later called Charles Spurgeon as its pastor and became the Metropolitan Tabernacle.',
   'Gill’s <cite>Exposition of the New Testament</cite> (1746–1748) and <cite>Exposition of the Old Testament</cite> (1748–1763) cover the entire Bible verse by verse, often citing Jewish sources on the meaning of a word or custom. He also wrote <cite>A Body of Doctrinal Divinity</cite>. Theologically he was a strong Calvinist; how his views bore on the free offer of the gospel is still debated.'),
  facts=[('Tradition', 'Particular (Reformed) Baptist'), ('Work on this site', '<cite>Exposition of the Old and New Testaments</cite>'), ('License', 'Public domain')]),
 dict(id='barnes', name='Albert Barnes', dates='1798–1870',
  lede='American pastor whose plain, practical notes were written for Sunday School teachers and families.',
  body=P(
   'Albert Barnes was born in Rome, New York, studied at Hamilton College and Princeton Theological Seminary, and was ordained a Presbyterian minister. After a pastorate in Morristown, New Jersey, he served the First Presbyterian Church of Philadelphia from 1830 to 1867.',
   'He wrote his <cite>Notes, Explanatory and Practical</cite> in the early morning hours, before his pastoral work began. They were written so that Sunday School teachers, parents and ordinary readers could understand the text, and they sold well over a million copies in his lifetime. He later wrote notes on several Old Testament books as well.',
   'Barnes was a leader of the “New School” Presbyterians; he was tried for heresy in 1835 and acquitted. He was also an outspoken opponent of slavery and wrote a book-length case against it from Scripture.'),
  facts=[('Tradition', 'American Presbyterian'), ('Work on this site', '<cite>Notes on the New Testament</cite>'), ('License', 'Public domain')]),
 dict(id='kd', name='Keil & Delitzsch', dates='1861–1875 (German); English translation by T. & T. Clark',
  lede='The standard conservative scholarly commentary on the Old Testament for more than a century.',
  body=P(
   '<strong>Carl Friedrich Keil</strong> (1807–1888) studied under E. W. Hengstenberg in Berlin and taught for twenty-five years at the university of Dorpat (now Tartu, Estonia). A confessional Lutheran, he defended the historical reliability of the Old Testament. He wrote most of the commentary: the Pentateuch, the historical books, Jeremiah, Ezekiel, Daniel and the Minor Prophets.',
   '<strong>Franz Delitzsch</strong> (1813–1890) taught at Rostock, Erlangen and Leipzig and was one of the leading Hebraists of his century. He knew the rabbinic literature deeply, translated the New Testament into Hebrew, and founded an institute in Leipzig to help Christians understand Judaism. He wrote on Job, Psalms, Proverbs, Ecclesiastes, the Song of Songs and Isaiah.',
   'Their <cite>Biblical Commentary on the Old Testament</cite> works closely with the Hebrew text, grammar and history, while reading the Old Testament as Christian Scripture.'),
  facts=[('Tradition', 'German Lutheran'), ('Work on this site', '<cite>Biblical Commentary on the Old Testament</cite> (English translation)'), ('License', 'Public domain')]),
 dict(id='scofield', name='C. I. Scofield', dates='1843–1921',
  lede='His reference notes shaped how generations of American evangelicals read the Bible, especially prophecy.',
  body=P(
   'Cyrus Ingerson Scofield was born in Michigan and grew up in Tennessee. He served in the Confederate army, then studied law, served in the Kansas legislature and was briefly U.S. Attorney for Kansas. His early life included legal and financial troubles that critics still point to.',
   'He professed faith in Christ in St. Louis in 1879 and was discipled by the Presbyterian pastor James H. Brookes. Ordained a Congregational minister, he pastored the First Congregational Church of Dallas and later a church in Northfield, Massachusetts, and founded a Bible correspondence course.',
   'The <cite>Scofield Reference Bible</cite> was published by Oxford University Press in 1909 and revised in 1917. Its notes, printed alongside the King James text, introduce each book, define key terms and trace themes across Scripture. They popularized dispensational premillennialism, and many readers met that system first through these notes. The 1917 notes are in the public domain; later revisions are not.'),
  facts=[('Tradition', 'American evangelical (dispensational)'), ('Work on this site', '<cite>Scofield Reference Bible</cite> notes (1917 edition)'), ('License', 'Public domain')]),
 dict(id='rashi', name='Rashi', dates='1040–1105',
  lede='Rabbi Shlomo Yitzchaki of Troyes, the most widely studied Jewish commentator on the Hebrew Bible.',
  body=P(
   '“Rashi” is an acronym of his name, Rabbi Shlomo Yitzchaki. He was born in Troyes, in the Champagne region of France, studied in the great Jewish academies of Mainz and Worms in the Rhineland, and returned to Troyes to found his own school.',
   'He wrote commentaries on nearly the whole Hebrew Bible and on most of the Babylonian Talmud. His aim was the plain sense of the text (<em>peshat</em>), explained briefly and clearly, though he also drew on the rabbinic tradition (<em>midrash</em>) where he thought it helped. He often glossed hard words in the Old French of his day, which makes his work a source for the history of French as well.',
   'His Torah commentary was the first dated book ever printed in Hebrew (1475). It reached Christian readers too: the medieval scholar Nicholas of Lyra relied on Rashi heavily, and through Lyra his readings influenced Martin Luther and the Reformation translators. Readers will find that he reads the text as a Jewish teacher, not a Christian one, which is often exactly what makes him useful for understanding the Hebrew.'),
  facts=[('Tradition', 'Jewish (medieval French)'), ('Work on this site', 'Rashi’s commentary on the Hebrew Bible, in Hebrew with an English translation prepared for <a href="https://rashicommentary.com/">RashiCommentary.com</a>'),
         ('License', 'Hebrew text public domain; English translation dedicated to the public domain (CC0)')]),
 dict(id='calvin', name='John Calvin', dates='1509–1564',
  lede='French Reformer and pastor of Geneva, whose commentaries cover most of the Bible.',
  body=P(
   'John Calvin (Jean Cauvin) was born at Noyon in Picardy, in northern France. He studied in Paris and then law at Orléans and Bourges. Around 1533 he embraced the Reformation, and he soon had to leave France. In 1536, at Basel, he published the first edition of his <cite>Institutes of the Christian Religion</cite>, which he revised and enlarged for the rest of his life.',
   'Passing through Geneva that same year, he was persuaded by Guillaume Farel to stay and help reform the church there. Expelled in 1538, he spent three years in Strasbourg as pastor of a congregation of French refugees, where he married Idelette de Bure. Geneva called him back in 1541, and he served there as pastor and teacher until his death in 1564.',
   'Calvin preached and lectured through book after book of the Bible, and his commentaries grew out of that work, beginning with Romans in 1540. He commented on every book of the New Testament except 2 and 3 John and Revelation, and on much of the Old Testament, including the books of Moses (arranged as a harmony), Joshua, the Psalms, the Prophets and Daniel. He aimed at what he called “lucid brevity”: to explain the plain sense of the text and leave long digressions to the <cite>Institutes</cite>.',
   'The English text on this site is the translation published by the Calvin Translation Society in Edinburgh between 1843 and 1855. Where a note begins with the passage it explains, the Bible text itself is left out here, since it is already on the screen.'),
  facts=[('Tradition', 'Reformed'), ('Work on this site', 'Calvin’s Commentaries, Calvin Translation Society English edition (1843–1855)'), ('License', 'Public domain')]),
 dict(id='rieger', name='Carl Heinrich Rieger', dates='1726–1791',
  lede='Stuttgart court preacher and Pietist, whose devotional notes on the New Testament were read in German homes for generations.',
  body=P(
   'Carl Heinrich Rieger was born in Stuttgart, the younger son of Georg Konrad Rieger, a well-known Pietist preacher of the Lutheran church of Württemberg. He studied theology at Tübingen and spent his life in the ministry in Stuttgart, where he became court preacher (<em>Hofprediger</em>). He died there in 1791.',
   'He belonged to the Pietist movement in Württemberg, which in his day was shaped by Johann Albrecht Bengel. It joined careful study of the Bible with an emphasis on conversion, prayer and a holy life, and Rieger’s writing has that same warmth.',
   'His <cite>Betrachtungen über das Neue Testament</cite> (Meditations on the New Testament) were published after his death, together with short meditations on the Psalms and the twelve Minor Prophets. They are written for growth “in the grace and knowledge of our Lord and Saviour Jesus Christ” (2 Peter 3:18), not for scholars. The text here follows the Stuttgart editions of 1833 and 1835, in the original German and spelling.'),
  facts=[('Tradition', 'Lutheran (Württemberg Pietism)'), ('Work on this site', '<cite>Betrachtungen über das Neue Testament</cite> and <cite>Kurze Betrachtungen über die Psalmen und die zwölf kleinen Propheten</cite>, in German'), ('License', 'Public domain')]),
 dict(id='kant', name='Kanttekeningen (Statenvertaling)', dates='1637',
  lede='The marginal notes of the Dutch States Translation, made by the translators appointed by the Synod of Dort.',
  body=P(
   'In 1618–1619 the Synod of Dort, a gathering of Reformed churches from the Netherlands and abroad, resolved that the Bible should be translated afresh into Dutch from the Hebrew and Greek. The States-General of the Dutch Republic paid for the work, which is why it is called the <em>Statenvertaling</em>, the States Translation. A small team of translators did the work, led on the Old Testament by Johannes Bogerman, the synod’s president, and their drafts were checked by revisers chosen from each province.',
   'The translation was published at Leiden in 1637. Alongside the text the translators printed thousands of notes, the <em>kanttekeningen</em> (margin notes): they give the literal meaning of a Hebrew or Greek word, other possible renderings, explanations of names, customs and places, cross references, and brief doctrinal comments in the Reformed tradition.',
   'The Statenvertaling shaped the Dutch language much as the King James Version shaped English, and its notes were read with it in Dutch homes and churches for three centuries. On this site each note appears beside the verse it explains, numbered as in the original, in the original Dutch; the Statenvertaling text itself is among the Bible translations.'),
  facts=[('Tradition', 'Dutch Reformed'), ('Work on this site', 'The <em>kanttekeningen</em> of the Statenvertaling (1637), in Dutch'), ('License', 'Public domain')]),
 dict(id='burkitt', name='William Burkitt', dates='1650–1703',
  lede='English pastor whose plain, practical notes on the New Testament were a household book for two centuries.',
  body=P(
   'William Burkitt was born at Hitcham in Suffolk, the son of a minister, and studied at Pembroke Hall, Cambridge. He was ordained in the Church of England and served as a country pastor at Milden in Suffolk for more than twenty years. In 1692 he became vicar of Dedham in Essex, where he stayed until his death in 1703.',
   'He was known as a faithful preacher and a generous pastor who gave much of his income to the poor. He wrote short books of counsel for ordinary believers, such as <cite>The Poor Man’s Help and Young Man’s Guide</cite>.',
   'His <cite>Expository Notes, with Practical Observations, on the New Testament</cite> grew out of his preaching. The notes on the Gospels appeared in 1700, and the rest of the New Testament was finished after his death. Each passage is explained briefly and then applied to the reader’s life. The book went through dozens of editions in Britain and America and was one of the most widely read commentaries of the 1700s.'),
  facts=[('Tradition', 'Church of England (evangelical)'), ('Work on this site', '<cite>Expository Notes, with Practical Observations, on the New Testament</cite>'), ('License', 'Public domain')]),
 dict(id='catena', name='Catena Aurea (Thomas Aquinas)', dates='c. 1263–1267',
  lede='A “golden chain” of comments on the four Gospels, gathered from the early church fathers by Thomas Aquinas.',
  body=P(
   'Thomas Aquinas (about 1225–1274) was an Italian Dominican friar who taught theology at Paris, Naples and other cities. He was one of the most influential theologians of the Middle Ages.',
   'At the request of Pope Urban IV, Thomas collected comments on the four Gospels from the writings of the church fathers. He arranged them verse by verse into one continuous commentary. Later readers called it the <cite>Catena Aurea</cite>, the “golden chain.” Its links are drawn from more than eighty writers, Greek and Latin, among them Chrysostom, Augustine, Jerome, Ambrose, Hilary, Origen, Gregory the Great and Bede. Thomas had some Greek fathers translated into Latin for the purpose.',
   'The English text here is the translation edited by John Henry Newman and published at Oxford in 1841–1845. Each comment is labeled with the father it comes from. A label such as “Pseudo-Chrysostom” means the passage was once attributed to that writer. The quoted Gospel text at the head of each section is left out here, since it is already on the screen. The book is offered as a witness to how the early church read the Gospels, not as a guide to doctrine.'),
  facts=[('Tradition', 'Roman Catholic (medieval)'), ('Work on this site', '<cite>Catena Aurea</cite> on the four Gospels, Newman’s Oxford translation (1841–1845)'), ('License', 'Public domain')]),
 dict(id='lightfoot', name='John Lightfoot', dates='1602–1675',
  lede='English Hebraist who read the Gospels in the light of the Talmud and the other Jewish writings of their time.',
  body='<p>John Lightfoot was born at Stoke-on-Trent in Staffordshire, the son of a vicar, and studied at Christ’s College, Cambridge. After serving as a curate and then a country rector in Staffordshire, he gave himself to the study of Hebrew and of the rabbinic writings, which few Christian scholars of his day could read.</p><p>He was one of the original members of the Westminster Assembly in 1643, where he often argued his own position, and he kept a journal of its debates. He became master of St. Catharine’s Hall, Cambridge, and rector of Great Munden in Hertfordshire, and in 1654 he served as vice-chancellor of the university. He also helped Brian Walton prepare the London Polyglot Bible. In 1668 he was made a canon of Ely Cathedral, and he died at Ely in 1675.</p><p>His <cite>Horae Hebraicae et Talmudicae</cite> (Hebrew and Talmudical Exercitations) appeared in Latin from 1658, beginning with Matthew; the parts on Acts and Romans were published after his death. Passage by passage, he gathers from the Talmud, the Targums and other Jewish sources whatever sheds light on the language, customs, places and hopes of Jesus’ day. He used these writings as witnesses to the world of the New Testament, not as authorities over it. The English text here is the translation first printed in his collected <cite>Works</cite> (1684), as re-edited by Robert Gandell at Oxford in 1859.</p>',
  facts=[('Tradition', 'English Puritan (Church of England)'), ('Work on this site', '<cite>Horae Hebraicae et Talmudicae</cite> (Hebrew and Talmudical Exercitations), English translation'), ('License', 'Public domain')]),
 dict(id='geneva', name='Geneva Bible Notes', dates='1560–1599',
  lede='The study notes of the English Reformation’s Bible, read by Shakespeare, the Puritans and the Pilgrims.',
  body='<p>When Mary I restored Roman Catholicism in England (1553–1558), many English Protestants fled abroad. A group of these Marian exiles in Geneva, the city of John Calvin and Theodore Beza, set out to make a new English Bible from the Hebrew and Greek. William Whittingham led the work and was responsible for the New Testament, published in 1557; Anthony Gilby oversaw the Old Testament, with Thomas Sampson and others.</p><p>The whole Bible appeared at Geneva in 1560, dedicated to Queen Elizabeth. It was printed in clear roman type, divided into numbered verses throughout, and supplied, as its title page says, “with moste profitable annotations upon all the hard places.” The notes explain words, give the sense of difficult passages, and draw out doctrine and application in the Reformed tradition. In 1576 Laurence Tomson published a revised New Testament with notes drawn largely from Beza, and from 1599 many editions added notes on Revelation translated from the Latin of Franciscus Junius. The notes here follow that later form.</p><p>For nearly a century this was the Bible of English-speaking Protestants. Shakespeare quoted it, John Knox and Oliver Cromwell read it, and the Pilgrims brought it to America; more than 150 editions were printed. Some of its notes, which spoke of kings as tyrants, displeased James I, and the King James Version of 1611 was issued without notes. The last edition of the Geneva Bible was probably printed in 1644.</p>',
  facts=[('Tradition', 'English Reformed (Puritan)'), ('Work on this site', 'The notes of the Geneva Bible (1560), with Tomson’s New Testament notes and Junius’s notes on Revelation as printed from 1599'), ('License', 'Public domain')]),
 dict(id='family', name='Family Bible Notes', dates='1851–1853',
  lede='Brief, plain notes for American homes, prepared by Justin Edwards and published by the American Tract Society.',
  body='<p>Justin Edwards (1787–1853) was born in Westhampton, Massachusetts, graduated from Williams College in 1810, and in 1812 was ordained pastor of a Congregational church in Andover. He later served a church in Boston and helped found the American Temperance Society, becoming its secretary. From 1836 to 1842 he was president of Andover Theological Seminary, and afterward he led the American and Foreign Sabbath Union.</p><p>In his last years he prepared notes on the Bible for the American Tract Society, an interdenominational evangelical publisher founded in 1825 to spread inexpensive Christian literature. His purpose, as the book states it, was “to assist common readers to understand the meaning of the Holy Spirit in the Bible, and to draw from it such instructions as they may need.” The New Testament appeared in 1851, and the first Old Testament volume, Genesis to Job, in 1853, the year he died.</p><p>The notes are short and practical. A sentence or two explains a word, a custom or the sense of a verse, and many end with a plain lesson for the reader. They were printed with the references and marginal readings of the Polyglot Bible, for reading aloud at home and for Sunday School teachers, and the Society kept the Family Bible in print for years after Edwards’s death.</p>',
  facts=[('Tradition', 'American evangelical (interdenominational; Congregationalist editor)'), ('Work on this site', '<cite>The Family Bible, with Brief Notes and Instructions</cite>: the notes on the New Testament'), ('License', 'Public domain')]),
 dict(id='luther', name='Martin Luther', dates='1483–1546',
  lede='German Reformer whose rediscovery of justification by faith set off the Protestant Reformation.',
  body='<p>Martin Luther was born at Eisleben in Saxony and studied at the University of Erfurt. In 1505, after a terrifying thunderstorm, he entered the Augustinian friary at Erfurt. He was ordained a priest, earned his doctorate in theology in 1512, and became professor of the Bible at the university of Wittenberg, where he lectured on the Psalms, Romans, Galatians and Hebrews.</p><p>In those lectures he came to see that the righteousness of God revealed in the gospel is a gift received by faith, not a reward earned by works. His Ninety-five Theses against the sale of indulgences (1517) began the Reformation. Excommunicated by the pope and condemned at the Diet of Worms in 1521, he was hidden at the Wartburg castle, where he translated the New Testament into German; his complete German Bible appeared in 1534. In 1525 he married Katharina von Bora, and he spent the rest of his life preaching, teaching and writing at Wittenberg. He died on a visit to Eisleben in 1546. His harsh late writings against the Jews are a grievous stain on his legacy, and Lutheran churches have formally repudiated them.</p><p>Luther never wrote a commentary on the whole Bible. The notes here are gathered from English translations of his sermons, lectures and prefaces to the books of the Bible: the Lenker edition of his writings (1905–1909), Charles A. Hay’s translation of his commentary on the Sermon on the Mount (1892), the Philadelphia edition of his <cite>Works</cite> (from 1915), and Theodore Graebner’s abridged translation of his commentary on Galatians. They comment on selected passages, not on every verse.</p>',
  facts=[('Tradition', 'Lutheran'), ('Work on this site', 'Selections from Luther’s sermons, lectures and prefaces to the books of the Bible, in English translation'), ('License', 'Public domain')]),
 dict(id='pnt', name='B. W. Johnson', dates='1833–1894',
  lede='Restoration Movement teacher and editor whose People’s New Testament gave ordinary readers brief notes on the whole New Testament.',
  body='<p>Barton Warren Johnson was born in a log cabin in Tazewell County, Illinois. He studied at Walnut Grove Academy, the school that became Eureka College, and then at Bethany College in western Virginia, then led by Alexander Campbell, graduating in 1856.</p><p>He taught at Eureka College from 1857 and served as its president in 1862–1863. He was later secretary of his churches’ missionary society, a professor at Bethany, and from 1868 president of Oskaloosa College in Iowa. For some twenty years he was an editor of <cite>The Evangelist</cite> and then <cite>The Christian-Evangelist</cite> in St. Louis. He also wrote <cite>The Vision of the Ages</cite> (1881), on Revelation, a commentary on John, and lesson commentaries for Sunday School teachers.</p><p>Johnson belonged to the Restoration Movement (also called the Stone-Campbell Movement), from which come today’s Churches of Christ, Christian Churches and the Christian Church (Disciples of Christ). It sought to restore the faith and practice of the New Testament church and to unite Christians on the Bible alone. Readers will notice its convictions in places, especially its teaching that baptism is for the remission of sins. <cite>The People’s New Testament</cite> (1891), in two volumes, printed the King James and Revised Versions with short explanatory notes for families and Sunday School classes.</p>',
  facts=[('Tradition', 'Restoration Movement (Disciples of Christ)'), ('Work on this site', '<cite>The People’s New Testament, with Explanatory Notes</cite> (1891)'), ('License', 'Public domain')]),
 dict(id='tfg', name='McGarvey & Pendleton', dates='1914',
  lede='A harmony of the four Gospels with running comments, by the best-known Bible teacher of the Restoration Movement and his co-author.',
  body='<p><strong>John William McGarvey</strong> (1829–1911) was born in Hopkinsville, Kentucky, and graduated from Bethany College in 1850, where he was baptized and turned to the ministry. After preaching in Missouri, he became minister of the Main Street Christian Church in Lexington, Kentucky, in 1862. From 1865 he taught sacred history at the College of the Bible in Lexington, and he was its president from 1895 until his death. He was among the best-known defenders of the inspiration of the Bible against the higher criticism of his day. He also wrote a widely used <cite>Commentary on Acts of Apostles</cite> (1863) and, after a journey through Palestine, <cite>Lands of the Bible</cite> (1881).</p><p>McGarvey belonged to the Restoration Movement (also called the Stone-Campbell Movement), from which come today’s Churches of Christ, Christian Churches and the Christian Church (Disciples of Christ). It sought to restore the faith and practice of the New Testament church and to unite Christians on the Bible alone. McGarvey opposed instrumental music in worship as lacking New Testament warrant. Readers will notice the movement’s convictions in places, especially on baptism.</p><p><strong>Philip Y. Pendleton</strong> worked with McGarvey on this book and on a commentary on Paul’s letters published in 1916. <cite>The Fourfold Gospel</cite> (Cincinnati, 1914), published three years after McGarvey’s death, weaves Matthew, Mark, Luke and John into one chronological account in the American Standard Version, marks which Gospel each word comes from, and sets brief comments in brackets within the text. It was designed for Sunday School teachers and advanced students. On this site it is joined by McGarvey’s commentary on Acts.</p>',
  facts=[('Tradition', 'Restoration Movement (Churches of Christ / Disciples of Christ)'), ('Work on this site', '<cite>The Fourfold Gospel</cite> (1914), with McGarvey’s <cite>Commentary on Acts of Apostles</cite>'), ('License', 'Public domain')]),
 dict(id='tod', name='C. H. Spurgeon', dates='1834–1892',
  lede='The “Prince of Preachers,” whose Treasury of David is among the most loved commentaries on the Psalms in English.',
  body='<p>Charles Haddon Spurgeon was born at Kelvedon in Essex, the son and grandson of Congregational ministers. On a snowy Sunday in January 1850, at fifteen, he trusted Christ in a small Primitive Methodist chapel in Colchester, hearing a sermon on Isaiah 45:22: “Look unto me, and be ye saved.” That May he was baptized as a believer in the River Lark and joined the Baptists. Soon afterward he became pastor of the village chapel at Waterbeach, near Cambridge.</p><p>In 1854, at nineteen, he was called to the New Park Street Chapel in Southwark, London, the congregation John Gill had once served. The crowds soon outgrew every building; in 1861 the church moved into the Metropolitan Tabernacle, which seated some five thousand. He founded the Pastors’ College (1856) to train preachers and the Stockwell Orphanage (1867). In the “Down-Grade” controversy of 1887 he warned that his own denomination was drifting from the gospel, and he withdrew from the Baptist Union. He died at Menton, France, in 1892.</p><p><cite>The Treasury of David</cite> first appeared in parts in his monthly magazine, <cite>The Sword and the Trowel</cite>, and was published in seven volumes from 1869 to 1885, the fruit of some twenty years’ work. For each psalm Spurgeon gives his own exposition, verse by verse; then “Explanatory Notes and Quaint Sayings,” gathered from hundreds of older writers, especially the Puritans; and “Hints to the Village Preacher,” short sermon outlines for lay preachers. Spurgeon was a convinced Calvinist who pleaded freely with sinners to come to Christ, and the warmth of his own devotion runs through the whole work.</p>',
  facts=[('Tradition', 'Particular (Reformed) Baptist'), ('Work on this site', '<cite>The Treasury of David</cite> (1869–1885)'), ('License', 'Public domain')]),
]

MARK = '''<svg class="mark" viewBox="0 0 64 64" width="48" height="48" aria-hidden="true" focusable="false">
        <rect width="64" height="64" rx="14" fill="#1f3a5f"/>
        <path d="M32 9c4.6 5.2 6.4 9.2 6.4 12.6A6.4 6.4 0 0 1 32 28a6.4 6.4 0 0 1-6.4-6.4C25.6 18.2 27.4 14.2 32 9z" fill="#d4a94e"/>
        <path d="M32 17.5c1.9 2.3 2.7 4 2.7 5.4a2.7 2.7 0 0 1-5.4 0c0-1.4.8-3.1 2.7-5.4z" fill="#f6f1e7" opacity=".85"/>
        <path d="M30 29.5h4l-.6 3.5h-2.8z" fill="#d4a94e"/>
        <path d="M10 37.5c7.6-2.2 15-1.6 22 2.4 7-4 14.4-4.6 22-2.4V53c-7.6-2.2-15-1.6-22 2.4-7-4-14.4-4.6-22-2.4z" fill="none" stroke="#d4a94e" stroke-width="2.6" stroke-linejoin="round"/>
        <path d="M32 39.9V55.4" stroke="#d4a94e" stroke-width="2.2"/>
      </svg>'''

def page(title, body, desc):
    return restyle(f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — Reading His Word</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#1f3a5f">
<link rel="icon" href="../icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="../icons/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="../icons/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<link rel="stylesheet" href="/study/fonts/fonts.css">
<link rel="stylesheet" href="../style.css?v=20261218ug1">
</head>
<body>
<header class="masthead">
  <div class="wrap masthead-inner">
    <a class="brand" href="/study/" aria-label="Reading His Word Study Tools: back to your passage">
      {MARK}
      <span class="brand-text">
        <span class="wordmark">Reading His Word <span class="study-badge">Study</span></span>
      </span>
    </a>
    <nav class="sitenav" aria-label="Reading His Word">
      <a href="/">Home</a>
      <a href="/study/" class="active" aria-current="page">Study Tools</a>
      <a href="/lessons/">Lessons</a>
      <a href="/sermons/">Sermons</a>
      <a href="/about/">About</a>
    </nav>
  </div>
</header>
<main class="wrap bio-page">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <blockquote class="psalm">
      <p>&ldquo;Thy word is a lamp unto my feet, and a light unto my path.&rdquo;</p>
      <cite>Psalm 119:105 (KJV)</cite>
    </blockquote>
    <p class="cc0">This site's own code and writing are dedicated to the public domain under <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0 1.0</a>. Copy, print and share freely.</p>
  </div>
</footer>
<script>if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", {{ scope: "/" }}).catch(function () {{}});</script>
</body>
</html>
''')

# Title pages of each commentary's early editions, from Internet Archive scans (all public domain). Dick's bio has his photo.
TITLE_PAGES = {
 'henry': ('henry-title.jpg', 'Title page of Matthew Henry’s <cite>Exposition of the Old and New Testament</cite>, first American edition, vol. 1 (Philadelphia, 1828).', 'expositionofoldn01henr', 961),
 'jfb': ('jfb-title.jpg', 'Title page of Jamieson, Fausset and Brown’s <cite>Commentary, Critical and Explanatory, on the Old and New Testaments</cite>, vol. 1 (Hartford, 1873).', 'commentarycritic00jami', 887),
 'clarke': ('clarke-title.jpg', 'Title page of Adam Clarke’s Bible with <cite>a Commentary and Critical Notes</cite>, vol. 1 (New York, 1843).', 'holybiblecontai01clar', 983),
 'gill': ('gill-title.jpg', 'Title page of John Gill’s <cite>Exposition of the Old Testament</cite>, vol. 2 (London, 1764), printed for the author.', 'expositionofoldt0002gill', 1010),
 'scofield': ('scofield-title.jpg', 'Title page of <cite>The Scofield Reference Bible</cite>, new and improved edition (New York: Oxford University Press, 1917).', 'scofieldreferenc00unse', 966),
 'kd': ('kd-title.jpg', 'Title page of Keil and Delitzsch’s <cite>Biblical Commentary on the Old Testament</cite>, vol. 1, The Pentateuch (Edinburgh: T. &amp; T. Clark, 1869).', 'biblicalcomm01keiluoft', 1144),
 'barnes': ('barnes-title.jpg', 'Title page of Albert Barnes’s <cite>Notes, Explanatory and Practical, on the Acts of the Apostles</cite>, 10th edition (New York, 1849).', 'notesexplanatory1849barn', 1002),
 'rieger': ('rieger-title.jpg', 'Title page of Rieger’s <cite>Kurze Betrachtungen über die Psalmen</cite> (Stuttgart, 1835), published after his death; Bavarian State Library copy. No portrait of Rieger has been found.', '10269398bsb', 894),
 'rashi': ('rashi-title.jpg', 'The opening of Rashi’s commentary on the Torah as printed at Reggio di Calabria in 1475, the first dated printed Hebrew book.', 'perushrashialhat00rash', 839),
}

# Engraved portraits from frontispieces of 18th–19th-century books (Internet Archive scans, public domain).
# Engravings, lithographs, paintings and drawings first; photographs are fine too (Dick, Dec 5, 2026).
IA = 'https://archive.org/details/'
CM = 'https://commons.wikimedia.org/wiki/File:'
# id: (file, alt, caption, source link, source label, width, height)
PORTRAITS = {
 'henry': ('henry-portrait.jpg', 'Engraved portrait of Matthew Henry', 'Matthew Henry, engraved by J. B. Longacre, frontispiece to the first American edition of his <cite>Exposition</cite> (Philadelphia, 1828).', IA + 'expositionofoldn01henr', 'Scan at the Internet Archive', 480, 802),
 'gill': ('gill-portrait.jpg', 'Engraved portrait of John Gill', 'John Gill at seventy-four, engraved by Russell after Chamberlin, frontispiece to John Rippon’s <cite>Brief Memoir of the Life and Writings of the Late Rev. John Gill</cite> (London, 1838).', IA + 'briefmemoiroflif00ripp', 'Scan at the Internet Archive', 480, 816),
 'clarke': ('clarke-portrait.jpg', 'Engraved portrait of Adam Clarke', 'Adam Clarke, engraved by A. H. Ritchie after Derby, frontispiece to <cite>The Life of the Rev. Adam Clarke</cite> (1859).', IA + 'abiographicalske00shenuoft', 'Scan at the Internet Archive', 480, 717),
 'barnes': ('barnes-portrait.jpg', 'Engraved portrait of Albert Barnes', 'Albert Barnes, engraved by John Sartain after a painting by John Neagle (Philadelphia, 1837).', CM + 'Albert_Barnes_(1798_–_1870).jpg', 'Image at Wikimedia Commons', 480, 670),
 'kd': [('kd-portrait.jpg', 'Lithograph portrait of Carl Friedrich Keil', 'Carl Friedrich Keil, lithograph, artist unknown.', CM + 'Carl_Friedrich_Keil.jpg', 'Image at Wikimedia Commons', 480, 476),
        ('kd-delitzsch.jpg', 'Painted portrait of Franz Delitzsch', 'Franz Delitzsch, oil portrait, about 1890 (Institutum Judaicum Delitzschianum, Münster).', CM + 'Portrait_of_Franz_Delitzsch_-_painting_-_circa_1890_-_Institutum_Judaicum_Delitzschianum_Münster,_Wilmergasse.jpg', 'Image at Wikimedia Commons', 480, 488)],
 'jfb': ('jfb-portrait.jpg', 'Engraved portrait of David Brown', 'David Brown of Aberdeen, about 1860, engraving. No engraved or painted portraits of Robert Jamieson or A. R. Fausset have been found.', CM + 'Rev_David_Brown_c.1860.png', 'Image at Wikimedia Commons', 354, 486),
 'calvin': ('calvin-portrait.jpg', 'Engraved portrait of John Calvin', 'John Calvin at fifty-three, engraving by René Boyvin (1562).', CM + 'Calvin_1562.jpg', 'Image at Wikimedia Commons', 500, 672),
 'kant': [('kant-bogerman.jpg', 'Engraved portrait of Johannes Bogerman', 'Johannes Bogerman (1576–1637), president of the Synod of Dort and leader of the Old Testament translators of the Statenvertaling; engraving, 1619 (Rijksmuseum).', CM + 'Portret_van_Johannes_Bogerman,_RP-P-OB-2428.jpg', 'Image at Wikimedia Commons', 500, 679),
          ('kant-title.jpg', 'Title page of the Statenvertaling, 1637', 'Title page of the first edition of the Statenvertaling (Leiden, 1637), printed by Paulus Aertsz. van Ravesteyn by order of the States-General.', CM + 'Statenvertaling_title_page.jpg', 'Image at Wikimedia Commons', 500, 816)],
 'scofield': ('scofield-portrait.jpg', 'Photograph of C. I. Scofield', 'C. I. Scofield, photograph, about 1920.', CM + 'ScofieldCI.jpg', 'Image at Wikimedia Commons', 500, 653), 'burkitt': ('burkitt-portrait.jpg', 'Engraved portrait of William Burkitt', 'William Burkitt, engraving by Gerard Vandergucht, about 1700 (National Library of Wales).', CM + 'Portrait_of_Gulielmus_Burkitt_A.M_(4671314).jpg', 'Image at Wikimedia Commons', 430, 680),
 'catena': ('catena-portrait.jpg', 'Painting of Thomas Aquinas', 'Saint Thomas Aquinas, panel by Carlo Crivelli from the Demidoff Altarpiece (1476; National Gallery, London).', CM + 'Carlo_Crivelli_007.jpg', 'Image at Wikimedia Commons', 500, 777),
 'rashi': ('rashi-portrait.jpg', 'Illustration of Rashi reading at a desk', 'Rashi as imagined by Meir Kunstadt on a Rosh Hashanah postcard, early 1900s. No portrait from Rashi’s own lifetime survives.', CM + 'Postcard_portrait_of_Rashi_by_Meir_Kunstadt,_early_1900s.jpg', 'Image at Wikimedia Commons', 480, 752),
 'lightfoot': ('lightfoot-portrait.jpg', 'Engraved portrait of John Lightfoot', 'John Lightfoot, engraving by Robert White, frontispiece to his collected <cite>Works</cite> (London, 1684); National Portrait Gallery, London.', 'https://commons.wikimedia.org/wiki/File:JohnLightfoot.jpg', 'Image at Wikimedia Commons', 489, 782),
 'geneva': ('geneva-title.jpg', 'Title page of the Geneva Bible, 1560', 'Title page of the first complete Geneva Bible (Geneva: Rowland Hall, 1560), with a woodcut of the Israelites at the Red Sea. No portraits of the translators have been found.', 'https://commons.wikimedia.org/wiki/File:Geneva_Bible.jpg', 'Image at Wikimedia Commons', 476, 750),
 'family': [('family-portrait.jpg', 'Engraved portrait of Justin Edwards', 'Justin Edwards, engraved by F. Halpin from a daguerreotype of 1852, frontispiece to William A. Hallock’s <cite>“Light and Love”: A Sketch of the Life and Labors of the Rev. Justin Edwards</cite> (New York: American Tract Society, 1855).', 'https://archive.org/details/cu31924031388857', 'Scan at the Internet Archive', 500, 502), ('family-title.jpg', 'Title page of the American Tract Society’s Family Bible, 1853', 'Title page of <cite>The Family Bible, with Brief Notes and Instructions</cite> by Justin Edwards, vol. 1, Genesis to Job (New York: American Tract Society, 1853); Princeton Theological Seminary Library copy.', 'https://archive.org/details/familybibleconta01edwa', 'Scan at the Internet Archive', 500, 882)],
 'luther': ('luther-portrait.jpg', 'Painted portrait of Martin Luther', 'Martin Luther, painting by Lucas Cranach the Elder, 1528 (Veste Coburg).', 'https://commons.wikimedia.org/wiki/File:Lucas_Cranach_d.Ä._-_Martin_Luther,_1528_(Veste_Coburg).jpg', 'Image at Wikimedia Commons', 500, 791),
 'pnt': ('pnt-portrait.jpg', 'Photograph of B. W. Johnson', 'B. W. Johnson, photograph printed in J. H. Garrison, ed., <cite>The Old Faith Restated</cite> (St. Louis: Christian Publishing Co., 1891).', 'https://archive.org/details/oldfaithrestated00garr', 'Scan at the Internet Archive', 500, 711),
 'tod': ('tod-portrait.jpg', 'Portrait print of C. H. Spurgeon', 'C. H. Spurgeon, print from a photograph by Elliott &amp; Fry, about 1880, with his signature (National Library of Wales).', 'https://commons.wikimedia.org/wiki/File:Portrait_of_Charles_Haddon_Spurgeon_(4674599).jpg', 'Image at Wikimedia Commons', 500, 705),
 'tfg': ('tfg-portrait.jpg', 'Photograph of J. W. McGarvey', 'J. W. McGarvey, photograph printed in J. H. Garrison, ed., <cite>The Old Faith Restated</cite> (St. Louis: Christian Publishing Co., 1891). No portrait of Philip Y. Pendleton has been found.', 'https://archive.org/details/oldfaithrestated00garr', 'Scan at the Internet Archive', 500, 710),
}

# ---------------------------------------------------------------------------------------------------
# Every interface language (Dick, Dec 5, 2026): the same pages translated, at commentators/<code>/.
# Text: langpacks/bios-en.json (English source, kept in step with BIOS above by export_en()),
# langpacks/bios/<code>.json (translations, same structure). Chrome (brand, menu, Psalm, CC0 line) from i18n.js.
LP = '/home/claude/langpacks'
UI = json.load(open(f'{LP}/ui-all.json'))
SERMONS_LABEL = {'tk': 'Wagyzlar', 'tg': 'Мавъизаҳо', 'ky': 'Насааттар', 'kk': 'Уағыздар', 'uz': 'Vaʼzlar', 'en': 'Sermons', 'es': 'Sermones', 'fr': 'Sermons', 'de': 'Predigten', 'zh': '讲道', 'pt': 'Sermões', 'pt-PT': 'Sermões', 'it': 'Sermoni', 'nl': 'Preken', 'pl': 'Kazania', 'uk': 'Проповіді', 'vi': 'Bài giảng', 'sw': 'Mahubiri', 'ht': 'Prèch', 'hi': 'उपदेश', 'ar': 'عظات', 'am': 'ስብከቶች', 'ta': 'பிரசங்கங்கள்', 'te': 'ప్రసంగాలు', 'ko': '설교', 'zh-TW': '講道', 'yo': 'Ìwàásù', 'tl': 'Mga Sermon', 'ru': 'Проповеди', 'ug': 'ۋەزلەر', 'bn': 'উপদেশ', 'ha': 'Wa’azozi', 'ln': 'Masakoli', 'my': 'တရားဒေသနာများ'}
NAMES_EN = {b['id']: b['name'] for b in BOOKS}

def export_en():
    paras = lambda body: re.findall(r'<p>(.*?)</p>', body, re.S)
    en = json.load(open(f'{LP}/bios-en.json'))
    en['bios'] = [{'id': b['id'], 'name': b['name'], 'dates': b['dates'], 'lede': b['lede'], 'body': paras(b['body']),
                   'facts': [list(f) for f in b['facts']], 'cover': b.get('cover')} for b in BIOS]
    en['titlePages'] = {k: {'caption': v[1]} for k, v in TITLE_PAGES.items()}
    en['portraits'] = {k: [{'alt': x[1], 'caption': x[2], 'label': x[4]} for x in (v if isinstance(v, list) else [v])] for k, v in PORTRAITS.items()}
    json.dump(en, open(f'{LP}/bios-en.json', 'w'), ensure_ascii=False, indent=1)
    return en

def describe_in(lang, U, names):
    bk = UI['books'].get(lang, {})
    loc = lambda n: bk.get(next(b['id'] for b in BOOKS if b['name'] == n), n)
    ot = [b['name'] for b in BOOKS if b['t'] == 'ot']; nt = [b['name'] for b in BOOKS if b['t'] == 'nt']; s = set(names)
    if s >= set(ot) and s >= set(nt): return U['covAll']
    if s == set(nt): return U['covNT']
    if s == set(ot): return U['covOT']
    part = []
    for group, whole, exc in ((ot, 'wholeOT', 'exceptOT'), (nt, 'wholeNT', 'exceptNT')):
        have = [n for n in group if n in s]
        if not have: continue
        miss = [n for n in group if n not in s]
        if len(have) == len(group): part.append(U[whole])
        elif len(miss) <= 3: part.append(U[exc].replace('{0}', U['listSep'].join(loc(n) for n in miss)))
        else: part.append(U['listSep'].join(loc(n) for n in have))
    return U['and'].join(part)

def page_in(lang, title, body, desc, path, alts):
    st = dict(UI['str']['en']); st.update(UI['str'].get(lang, {}))
    pre = '' if lang == 'en' else '/' + lang.lower()
    hl = {'pt': 'pt-BR', 'zh': 'zh-Hans', 'zh-TW': 'zh-Hant-TW'}.get(lang, lang)
    rtl = ' dir="rtl"' if lang in ('ar', 'ug') else ''   # right-to-left languages
    alt = ''.join(f'<link rel="alternate" hreflang="{ {"pt": "pt-BR", "zh": "zh-Hans", "zh-TW": "zh-Hant-TW"}.get(c, c) }" href="https://readinghisword.com{u}">' for c, u in alts.items())
    langs = ' · '.join(f'<a href="{alts[l["code"]]}" lang="{l["code"]}"{" aria-current=\"true\"" if l["code"] == lang else ""}>{html.escape(l["name"])}</a>' for l in UI['langs'] if l['code'] in alts)
    return restyle(f'''<!DOCTYPE html>
<html lang="{hl}"{rtl}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} — {html.escape(st["brand"])}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#1f3a5f">
<link rel="canonical" href="https://readinghisword.com{path}">
{alt}
<link rel="icon" href="/study/icons/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/study/icons/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="/study/icons/apple-touch-icon.png">
<link rel="manifest" href="/manifest.json">
<link rel="stylesheet" href="/study/fonts/fonts.css">
<link rel="stylesheet" href="/study/style.css?v=20261218ug1">
</head>
<body>
<header class="masthead">
  <div class="wrap masthead-inner">
    <a class="brand" href="/study/">
      {MARK}
      <span class="brand-text">
        <span class="wordmark">{html.escape(st["brand"])} <span class="study-badge">{html.escape(st["badge"])}</span></span>
      </span>
    </a>
    <nav class="sitenav" aria-label="{html.escape(st["brand"])}">
      <a href="{pre}/">{html.escape(st["home"])}</a>
      <a href="/study/" class="active" aria-current="page">{html.escape(st["studyTools"])}</a>
      <a href="{pre}/lessons/">{html.escape(st["lessons"])}</a>
      <a href="{pre}/sermons/">{html.escape(SERMONS_LABEL.get(lang, "Sermons"))}</a>
      <a href="{pre}/about/">{html.escape(st["about"])}</a>
    </nav>
  </div>
</header>
<main class="wrap bio-page">
{body}
<p class="bio-langs">{langs}</p>
</main>
<footer class="site-footer">
  <div class="wrap">
    <blockquote class="psalm">
      <p>{html.escape(st["psalm"])}</p>
      <cite>{html.escape(st["psalmCite"])}</cite>
    </blockquote>
    <p class="cc0">{st["cc0"]}</p>
  </div>
</footer>
<script>if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js", {{ scope: "/" }}).catch(function () {{}});</script>
</body>
</html>
''')

def rtl_nums(lang, page):
    # right-to-left pages: keep number ranges (1798–1870) in reading order
    return re.sub(r'(\d)–(\d)', '\\1\u200e–\u200e\\2', page) if lang in ('ar', 'ug') else page

def slug(cid): return 'dick-clark' if cid == 'dick' else cid
def url(lang, cid=None):
    base = '/study/commentators/' + ('' if lang == 'en' else lang.lower() + '/')
    return base + (slug(cid) + '.html' if cid else '')

def render(lang, D, langs_done):
    U = D['ui']; out_dir = OUT if lang == 'en' else f'{OUT}/{lang.lower()}'
    os.makedirs(out_dir, exist_ok=True)
    IMG = '/study/commentators/'
    items = []
    for b, be in zip(D['bios'], BIOS):
        cid = b['id']; assert cid == be['id']
        eb = next(x for x in EN['bios'] if x['id'] == cid)
        L = ' lang="en"' if lang != 'en' and b['lede'] == eb['lede'] else ''   # this bio is still in English
        Lc = lambda t, e: L if t == e else ''   # its facts and captions too, where they are still the English
        cov = b.get('cover') or U['covSentence'].replace('{0}', describe_in(lang, U, COV[cid]))
        facts = ''.join(f'<dt{Lc(k, ek)}>{k}</dt><dd{Lc(v, ev)}>{v}</dd>' for (k, v), (ek, ev) in zip(b['facts'], eb['facts']))
        img = (f'<figure class="bio-photo"><img src="{IMG}{be["photo"]}" alt="{html.escape(U["photoAlt"])}" width="1400" height="932"></figure>' if be.get('photo') else '')
        after = ''
        if cid in PORTRAITS:
            ps = PORTRAITS[cid]; ps = ps if isinstance(ps, list) else [ps]
            for (f, _a, _c, src, _l, w, h), t, et in zip(ps, D['portraits'][cid], EN['portraits'][cid]):
                img += (f'<figure class="bio-title"><img src="{IMG}{f}" alt="{html.escape(t["alt"])}" width="{w}" height="{h}">'
                        f'<figcaption{Lc(t["caption"], et["caption"])}>{t["caption"]} <a href="{src}">{t["label"]}</a>.</figcaption></figure>')
        if cid in TITLE_PAGES:
            f, _cap, ia, h = TITLE_PAGES[cid]; cap = D['titlePages'][cid]['caption']
            fig = (f'<figure class="{"bio-title-page" if cid in PORTRAITS else "bio-title"}"><img src="{IMG}{f}" alt="{html.escape(html.unescape(re.sub("<[^>]+>", "", cap)))}" width="600" height="{h}" loading="lazy">'
                   f'<figcaption{Lc(cap, EN["titlePages"][cid]["caption"])}>{cap} <a href="https://archive.org/details/{ia}">{U["scanIA"]}</a>.</figcaption></figure>')
            if cid in PORTRAITS: after = fig
            else: img += fig
        body = (f'<p class="crumbs"><a href="/study/">{html.escape(U["crumbHome"])}</a> › <a href="{url(lang)}">{html.escape(U["commentators"])}</a></p>'
                f'<h1{L}>{html.escape(b["name"])}</h1><p class="dates">{html.escape(b["dates"])}</p>{img}'
                f'<p{L}><strong>{b["lede"]}</strong></p>{"".join(f"<p{L}>{p}</p>" for p in b["body"])}{after}'
                f'<dl class="facts">{facts}<dt>{html.escape(U["coverage"])}</dt><dd>{html.escape(cov)}</dd></dl>'
                f'<p><a href="/study/">{html.escape(U["back"])}</a></p>')
        alts = {l: url(l, cid) for l in langs_done}
        open(f'{out_dir}/{slug(cid)}.html', 'w').write(rtl_nums(lang, page_in(lang, b['name'], body, re.sub('<[^>]+>', '', b['lede']), url(lang, cid), alts)))
        items.append((SORT.get(cid, b['name']), f'<li><a href="{slug(cid)}.html">{html.escape(b["name"])}</a><span{L}>{html.escape(b["dates"])} · {re.sub("<[^>]+>", "", b["lede"])}</span></li>'))
    items = [it for _, it in sorted(items, key=lambda x: x[0])]
    idx = (f'<p class="crumbs"><a href="/study/">{html.escape(U["crumbHome"])}</a></p><h1>{html.escape(U["commentators"])}</h1>'
           f'<p>{U["indexIntro"]}</p><ul class="bio-list">{"".join(items)}</ul><p><a href="/study/">{html.escape(U["back"])}</a></p>')
    open(f'{out_dir}/index.html', 'w').write(rtl_nums(lang, page_in(lang, U['commentators'], idx, U['indexDesc'], url(lang), {l: url(l) for l in langs_done})))

SORT = {'lightfoot': 'Lightfoot', 'geneva': 'Geneva', 'family': 'Family Bible', 'luther': 'Luther', 'pnt': 'Johnson', 'tfg': 'McGarvey', 'tod': 'Spurgeon', 'burkitt': 'Burkitt', 'catena': 'Catena Aurea', 'calvin': 'Calvin', 'rieger': 'Rieger', 'kant': 'Statenvertaling', 'barnes': 'Barnes', 'dick': 'Clark', 'clarke': 'Clarke', 'gill': 'Gill', 'henry': 'Henry', 'jfb': 'Jamieson',
        'kd': 'Keil', 'rashi': 'Rashi', 'scofield': 'Scofield'}
COV = {b['id']: coverage(b['id']) for b in BIOS if not b.get('cover')}
EN = export_en()
ORDER = [l['code'] for l in UI['langs']]
done = ['en'] + [c for c in ORDER if c != 'en' and os.path.exists(f'{LP}/bios/{c}.json')]
for c in done:
    render(c, EN if c == 'en' else json.load(open(f'{LP}/bios/{c}.json')), done)
print('wrote commentator pages in', ', '.join(done))
