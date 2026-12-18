# Builds the preacher biography pages for the Sermons section (Dick, Dec 9, 2026: every sermon author gets a
# biography and portrait, like the commentators): study/preachers/<id>.html and study/preachers/index.html.
# Uses the commentator pages' chrome (study/commentators/henry.html). Hand-written text, public domain (CC0).
# Portraits are public-domain images from Wikimedia Commons, saved as study/preachers/<id>-portrait.jpg.
# Usage: python3 scripts/preachers.py <study dir to write into>
import html, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'study'), 'preachers')
os.makedirs(OUT, exist_ok=True)
CM = 'https://commons.wikimedia.org/wiki/File:'

P = [
 dict(id='spurgeon', name='Charles Haddon Spurgeon', dates='1834–1892', sermons='/study/sermons/',
  lede='The “Prince of Preachers”, whose sermons were printed every week for more than sixty years.',
  body=['Charles Spurgeon was born at Kelvedon in Essex and grew up partly in the home of his grandfather, a Congregational minister. In January 1850, sheltering from a snowstorm in a Primitive Methodist chapel in Colchester, he heard a lay preacher press Isaiah 45:22, “Look unto me, and be ye saved, all the ends of the earth”, and trusted Christ. He was baptized as a believer that spring and became a Baptist.',
        'At seventeen he was pastor of a village chapel at Waterbeach, near Cambridge. In 1854, at nineteen, he was called to New Park Street Chapel in Southwark, London, the congregation John Gill had served a century before. The crowds soon outgrew every hall, and in 1861 the church moved into the Metropolitan Tabernacle, which seated about six thousand. He was its pastor for the rest of his life.',
        'Beside his preaching he founded the Pastors’ College to train ministers and the Stockwell Orphanage, and wrote <cite>The Treasury of David</cite> on the Psalms. In the “Downgrade Controversy” of 1887 he left the Baptist Union over what he saw as its drift from the authority of Scripture. He died at Menton, in the south of France, in 1892.',
        'From 1855 a sermon was printed each week, first as <cite>The New Park Street Pulpit</cite> and then as <cite>The Metropolitan Tabernacle Pulpit</cite>; the series ran to sixty-three volumes and went on long after his death.'],
  facts=[['Tradition', 'Particular (Reformed) Baptist'], ['Sermons on this site', '<cite>The New Park Street Pulpit</cite> and <cite>The Metropolitan Tabernacle Pulpit</cite>']],
  img=('spurgeon-portrait.jpg', 'Painted portrait of Charles Haddon Spurgeon', 'Charles Haddon Spurgeon, portrait by Alexander Melville, 1885.', CM + 'Charles_Haddon_Spurgeon_by_Alexander_Melville.jpg')),
 dict(id='maclaren', name='Alexander Maclaren', dates='1826–1910', sermons='/study/sermons/maclaren.html',
  lede='For forty-five years the preacher of Union Chapel, Manchester, and one of the great expository preachers of the nineteenth century.',
  body=['Alexander Maclaren was born in Glasgow, the son of a Baptist lay preacher. He trained for the ministry at Stepney College, the London Baptist college, and at twenty took a small congregation at Portland Chapel in Southampton, where he stayed twelve years.',
        'In 1858 he became minister of Union Chapel, Manchester, and served it until 1903. He prepared each sermon with great care, working from the Hebrew and Greek, and preached without notes. He was twice president of the Baptist Union and in 1905 presided over the first Baptist World Congress in London, where the Baptist World Alliance was formed.',
        'His sermons were published in many volumes during his lifetime. In his last years he gathered them into the <cite>Expositions of Holy Scripture</cite>, which move through the Bible book by book. He died in Edinburgh in 1910.'],
  facts=[['Tradition', 'Baptist'], ['Sermons on this site', '<cite>Expositions of Holy Scripture</cite>']],
  img=('maclaren-portrait.jpg', 'Portrait of Alexander Maclaren', 'Alexander Maclaren, from the painting by Sir George Reid (Manchester City Art Gallery); frontispiece to E. T. McLaren, <cite>Dr. McLaren of Manchester: A Sketch</cite> (London: Hodder and Stoughton, 1911).', CM + 'Dr._McLaren_of_Manchester,_a_sketch_(IA_drmclarenofmanch00mcla).pdf')),
 dict(id='whitefield', name='George Whitefield', dates='1714–1770', sermons='/study/sermons/whitefield.html',
  lede='The great open-air evangelist of the eighteenth century, on both sides of the Atlantic.',
  body=['George Whitefield was born at the Bell Inn in Gloucester, where his mother kept the tavern. As a poor student at Pembroke College, Oxford, he joined the “Holy Club” of John and Charles Wesley, and in 1735, after a long struggle, came to rest in the new birth by faith in Christ. He was ordained in the Church of England in 1736.',
        'When churches closed their pulpits to him, he began in 1739 to preach in the open air, first to the coal miners of Kingswood near Bristol, and persuaded John Wesley to do the same. His voice could reach crowds of many thousands.',
        'He crossed the Atlantic seven times and was the leading preacher of the Great Awakening in the American colonies, where Benjamin Franklin, who never professed faith, became his printer and friend. He founded the Bethesda orphanage near Savannah, Georgia. Unlike Wesley he held Calvinist convictions, and the two parted over them while remaining friends. He died at Newburyport, Massachusetts, in 1770, the morning after preaching, and is buried beneath the pulpit of the Old South Presbyterian Church there.'],
  facts=[['Tradition', 'Church of England; Calvinistic Methodist'], ['Sermons on this site', 'Sermons from volumes 5 and 6 of his <cite>Works</cite> (1772)']],
  img=('whitefield-portrait.jpg', 'Portrait of George Whitefield', 'George Whitefield, portrait by John Russell, about 1770.', CM + 'George_Whitefield_by_John_Russell.jpg')),
 dict(id='wesley', name='John Wesley', dates='1703–1791', sermons='/study/sermons/wesley.html',
  lede='Founder of Methodism, an itinerant preacher for more than fifty years.',
  body=['John Wesley was born at Epworth in Lincolnshire, the fifteenth child of Samuel Wesley, the rector, and his wife Susanna. At five he was rescued from the burning rectory and afterward called himself “a brand plucked out of the fire.” He studied at Christ Church, Oxford, became a fellow of Lincoln College, and led the “Holy Club” with his brother Charles.',
        'After an unhappy mission to Georgia (1735–1737), on 24 May 1738, at a meeting in Aldersgate Street in London, he felt his heart “strangely warmed” as Luther’s preface to Romans was read, and was assured that Christ had taken away his sins. The next year, at George Whitefield’s urging, he began preaching in the open air.',
        'For the rest of his life he travelled the British Isles on horseback, preaching often several times a day and organizing the converts into societies, classes and bands. He remained a clergyman of the Church of England, and Methodism became a separate church only after his death. His theology was Arminian, with a strong emphasis on assurance and on holiness of heart and life. He died in London in 1791.',
        'His <cite>Sermons on Several Occasions</cite>, which he prepared and arranged himself, became a doctrinal standard of the Methodist churches.'],
  facts=[['Tradition', 'Church of England; Methodist'], ['Sermons on this site', '<cite>Sermons on Several Occasions</cite>, from volumes 1–3 of his <cite>Works</cite> (1771)']],
  img=('wesley-portrait.jpg', 'Painted portrait of John Wesley', 'John Wesley in old age, portrait by George Romney, about 1788–1789.', CM + 'Portrait_of_John_Wesley_(by_George_Romney).jpg')),
 dict(id='moody', name='D. L. Moody', dates='1837–1899', sermons='/study/sermons/moody.html',
  lede='The leading American evangelist of the later nineteenth century, never ordained, who preached to millions.',
  body=['Dwight Lyman Moody was born at Northfield, Massachusetts. His father died when he was four, and he left school early. Working in his uncle’s shoe store in Boston, he was led to Christ in 1855 by his Sunday School teacher, Edward Kimball, who came to the store to speak to him.',
        'In Chicago he sold shoes, then gave himself wholly to a mission Sunday School for poor children, which grew into a church, and to the Young Men’s Christian Association. During the Civil War he worked with the U.S. Christian Commission among soldiers. After the Chicago fire of 1871 destroyed his church and home, he turned to evangelism.',
        'His campaigns in Britain from 1873 to 1875, with the singer Ira Sankey, drew enormous crowds and made him famous; later campaigns filled halls across America. He founded the Northfield Seminary for girls (1879), the Mount Hermon School for boys (1881) and, in Chicago, the training school that became the Moody Bible Institute. He died at Northfield in 1899.'],
  facts=[['Tradition', 'Evangelical (Congregationalist)'], ['Sermons on this site', 'Sermons and addresses from eight of his books']],
  img=('moody-portrait.jpg', 'Photograph of D. L. Moody', 'D. L. Moody, photograph by Barron Fredricks, New York, published about 1900 (Library of Congress).', CM + 'Dwight_Lyman_Moody_c.1900.jpg')),
 dict(id='mcheyne', name='Robert Murray M’Cheyne', dates='1813–1843', sermons='/study/sermons/mcheyne.html',
  lede='A Scottish minister who died at twenty-nine and is remembered for the holiness of his life and his Bible-reading plan.',
  body=['Robert Murray M’Cheyne was born in Edinburgh and studied at the University there and at the Divinity Hall under Thomas Chalmers. The death of his elder brother David in 1831 brought him to a living faith.',
        'After a year as assistant at Larbert and Dunipace, he became in 1836 the first minister of St Peter’s Church, Dundee, a new parish among the mill workers. In 1839 he went with Andrew Bonar and others on a mission of inquiry to Palestine and Europe about the Jewish people; while he was away a revival broke out at St Peter’s under William Chalmers Burns.',
        'He died of typhus in March 1843, at twenty-nine, after visiting the sick of his parish. His friend Andrew Bonar published his <cite>Memoir and Remains</cite> the next year, and it has seldom been out of print. His calendar for reading the whole Bible in a year, which he wrote for his congregation, is still widely used; it is the reading plan in these Study Tools.'],
  facts=[['Tradition', 'Church of Scotland (Evangelical)'], ['Sermons on this site', 'Sermons and lectures from his <cite>Memoir and Remains</cite> (1848) and <cite>Additional Remains</cite> (1849)']],
  img=('mcheyne-portrait.jpg', 'Engraved portrait of Robert Murray M’Cheyne', 'Robert Murray M’Cheyne, engraved frontispiece to Andrew A. Bonar, <cite>Memoir and Remains of the Rev. Robert Murray M’Cheyne</cite> (Philadelphia, 1844).', CM + 'Robert_Murray_McCheyne.jpg')),
 dict(id='ryle', name='J. C. Ryle', dates='1816–1900', sermons='/study/sermons/ryle.html',
  lede='Evangelical writer and the first Bishop of Liverpool, known for his plain, direct style.',
  body=['John Charles Ryle was born in Macclesfield, Cheshire, the son of a banker. At Eton and at Christ Church, Oxford, he was a fine scholar and a leading athlete, and took a first-class degree in classics. Around 1838 he came to faith in Christ. In 1841 his father’s bank failed, the family lost everything, and Ryle, who had expected a career in business and politics, was ordained in the Church of England in 1842.',
        'He served country parishes in Hampshire and Suffolk for nearly forty years, at Helmingham and then Stradbroke, and became the leading writer of the evangelical party, with tracts that sold in the millions and books such as <cite>Expository Thoughts on the Gospels</cite>, <cite>Knots Untied</cite> and <cite>Holiness</cite>.',
        'In 1880 he was named the first Bishop of Liverpool, where he worked to provide clergy and churches for the city’s poor. He retired in 1900 and died that year at Lowestoft.'],
  facts=[['Tradition', 'Church of England (Evangelical)'], ['Sermons on this site', 'Sermons and papers from six of his books, 1867–1900']],
  img=('ryle-portrait.jpg', 'Photograph of J. C. Ryle', 'J. C. Ryle, photograph by Herbert Rose Barraud, published 1888.', CM + 'JCRylePhoto.jpg')),
 dict(id='chrysostom', name='John Chrysostom', dates='c. 347–407', sermons='/study/sermons/chrysostom.html',
  lede='The greatest preacher of the early Greek church, called “Chrysostom”, the Golden-Mouthed.',
  body=['John was born at Antioch in Syria and studied rhetoric under the famous teacher Libanius. Turning from a legal career, he lived for some years as a monk and hermit in the hills outside the city, until poor health brought him back.',
        'Ordained deacon in 381 and priest in 386, he preached at Antioch for twelve years. Most of his homilies on whole books of the Bible come from this time. He explained the plain, literal sense of the text, in the manner of the Antiochene school, and pressed its moral meaning on his hearers, often sharply. The name Chrysostom, “golden-mouthed”, was given him after his death.',
        'In 398 he was made Archbishop of Constantinople. His preaching against luxury and his reforms made powerful enemies, among them the Empress Eudoxia and Theophilus, Bishop of Alexandria. He was deposed and exiled twice and died in 407 at Comana in Pontus, worn out by a forced march to a more distant exile.'],
  facts=[['Tradition', 'Early Greek church (honored by Eastern Orthodox, Catholic and Protestant Christians)'], ['Sermons on this site', 'Homilies on Matthew, John, Acts, Romans and Hebrews, in the <cite>Nicene and Post-Nicene Fathers</cite> translation (1888–1890)']],
  img=('chrysostom-portrait.jpg', 'Mosaic of John Chrysostom', 'John Chrysostom, mosaic in the north tympanum of Hagia Sophia, Istanbul, late 9th century.', CM + 'Johnchrysostom.jpg')),
 dict(id='augustine', name='Augustine of Hippo', dates='354–430', sermons='/study/sermons/augustine.html',
  lede='Bishop of Hippo in North Africa, the most influential theologian of the Latin church.',
  body=['Augustine was born at Thagaste in North Africa (today Souk Ahras, Algeria) to a pagan father and a Christian mother, Monica. He studied at Carthage, taught rhetoric there and in Rome, and for nine years followed the Manichees. Appointed professor of rhetoric at Milan, he came under the preaching of its bishop, Ambrose.',
        'In 386, in a garden in Milan, he heard a child’s voice say “Take up and read”, opened Paul’s letters at Romans 13:13–14, and gave himself to Christ. Ambrose baptized him at Easter 387. Returning to Africa, he was ordained priest at Hippo Regius in 391 and became its bishop about 395, serving until his death in 430, while the Vandals besieged the city.',
        'His <cite>Confessions</cite>, <cite>The City of God</cite> and his writings on grace shaped the theology of the Western church and of the Reformers. He preached several times a week to an ordinary congregation, and stenographers took his sermons down as he spoke.'],
  facts=[['Tradition', 'Early Latin church (honored by Catholic and Protestant Christians)'], ['Sermons on this site', '<cite>Sermons on Selected Lessons of the New Testament</cite>, in the <cite>Nicene and Post-Nicene Fathers</cite> translation']],
  img=('augustine-portrait.jpg', 'Painted portrait of Saint Augustine', 'Saint Augustine, painting by Philippe de Champaigne, about 1645–1650 (Los Angeles County Museum of Art).', CM + 'Saint_Augustine_by_Philippe_de_Champaigne.jpg')),
]

tpl = open(os.path.join(ROOT, 'study', 'commentators', 'henry.html'), encoding='utf-8').read()
HEAD, TAIL = tpl[:tpl.index('<main')], tpl[tpl.index('</main>') + 7:]
VER = re.search(r'style\.css\?v=(\w+)', open(os.path.join(ROOT, 'study', 'index.html'), encoding='utf-8').read()).group(1)
HEAD = re.sub(r'style\.css\?v=\w+', 'style.css?v=' + VER, HEAD)
# the main site's top bar, with its language menu pointing at the main site (not at Henry's translated pages)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study_header import header_inner
HEAD = re.sub(r'<div class="wrap masthead-inner">.*?(?=\s*</header>)', lambda m: header_inner('en', 'studyTools', 'Study'), HEAD, flags=re.S)

def page(title, desc, path, main):
    h = re.sub(r'<title>.*?</title>', f'<title>{html.escape(title)} — Reading His Word</title>', HEAD)
    h = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), h)
    h = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m.group(1) + 'https://readinghisword.com' + path, h)
    h = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m.group(1) + html.escape(title, quote=True), h)
    h = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), h)
    h = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m.group(1) + 'https://readinghisword.com' + path, h)
    return h + main + TAIL

def strip(s): return re.sub(r'<[^>]+>', '', s)
for p in P:
    f, alt, cap, src = p['img']
    main = ('<main class="wrap bio-page">\n'
      '<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/sermons/">Sermons</a> › <a href="/study/preachers/">Preachers</a></p>'
      f'<h1>{p["name"]}</h1><p class="dates">{p["dates"]}</p>'
      f'<figure class="bio-title"><img src="/study/preachers/{f}" alt="{html.escape(alt, quote=True)}" width="480"><figcaption>{cap} <a href="{html.escape(src, quote=True)}">Image at Wikimedia Commons</a>.</figcaption></figure>'
      f'<p><strong>{p["lede"]}</strong></p>' + ''.join(f'<p>{b}</p>' for b in p['body']) +
      '<dl class="facts">' + ''.join(f'<dt>{a}</dt><dd>{b}</dd>' for a, b in p['facts']) +
      f'<dt>Read them</dt><dd><a href="{p["sermons"]}">{p["name"]}’s sermons, by Bible passage</a></dd><dt>License</dt><dd>Public domain</dd></dl>'
      '<p><a href="/sermons/">← Back to Sermons</a></p>\n</main>')
    open(os.path.join(OUT, p['id'] + '.html'), 'w', encoding='utf-8').write(page(p['name'], strip(p['lede']), f'/study/preachers/{p["id"]}.html', main))

cards = ''.join(f'<li><a class="pr-card" href="/study/preachers/{p["id"]}.html"><img src="/study/preachers/{p["img"][0]}" alt="" width="72" height="90" loading="lazy">'
                f'<span><b>{p["name"]}</b> <small>{p["dates"]}</small><br><span class="muted">{p["lede"]}</span></span></a></li>' for p in P)
index = ('<main class="wrap bio-page">\n<p class="crumbs"><a href="/study/">Bible study</a> › <a href="/sermons/">Sermons</a></p><h1>The preachers</h1>'
         '<p>Who preached the sermons on this site: their lives, their times and their portraits.</p>'
         f'<ul class="pr-list">{cards}</ul><p><a href="/sermons/">← Back to Sermons</a></p>\n</main>')
open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page('The preachers', 'The lives of the preachers whose sermons are on Reading His Word.', '/study/preachers/', index))
json.dump({p['id']: {'name': p['name'], 'dates': p['dates'], 'img': p['img'][0]} for p in P}, open(os.path.join(OUT, 'preachers.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print(len(P), 'preacher pages in', OUT)
