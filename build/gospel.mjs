// /good-news/: the gospel and how to receive Christ, in four steps.
//
// Scripture is quoted from the Berean Standard Bible (public domain), as on the /bible/ pages.
// The page is static and reads fine without JavaScript; the bridge drawing is inline SVG so it
// prints and works offline.

const v = (ref, text) => `<blockquote class="gn-verse"><p>${text}</p><cite>${ref}</cite></blockquote>`;

const BRIDGE = `<figure class="gn-bridge">
<svg viewBox="0 0 640 230" role="img" aria-labelledby="gnBridgeT gnBridgeD">
<title id="gnBridgeT">The cross bridges the gap between us and God</title>
<desc id="gnBridgeD">Two cliffs face each other across a deep gap. The left cliff is labeled "Us" and the right "God". The gap is labeled "Sin". A cross lies across the gap from one cliff to the other.</desc>
<path d="M0 90 H205 L190 230 H0 Z" fill="#1f3a5f"/>
<path d="M640 90 H435 L450 230 H640 Z" fill="#1f3a5f"/>
<path d="M205 90 L190 230 H450 L435 90" fill="#f6f1e7"/>
<text x="320" y="200" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="17" font-weight="600" fill="#8a6d2b" letter-spacing="3">SIN</text>
<text x="100" y="130" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="600" fill="#f6f1e7">Us</text>
<text x="540" y="130" text-anchor="middle" font-family="Inter, Arial, sans-serif" font-size="20" font-weight="600" fill="#f6f1e7">God</text>
<rect x="150" y="74" width="340" height="16" rx="3" fill="#d4a94e"/>
<rect x="312" y="14" width="16" height="120" rx="3" fill="#d4a94e"/>
</svg>
<figcaption>Our sin leaves a gap no effort of ours can cross. Christ’s cross spans it.</figcaption>
</figure>`;

export function goodNewsBody() {
  return `<article class="card prose gospel">
<span class="eyebrow">The good news</span>
<h1>How to have peace with God</h1>
<p class="lede">The Bible’s message can be told in four steps. Take a few minutes with each one, and read the verses for yourself.</p>

<ol class="gn-steps">
<li><h2><span class="gn-n">1</span>God loves you and made you for life with Him</h2>
<p>God isn’t distant or indifferent. He made you, He knows you, and He loves you, not only humanity in general. He wants you to know Him, to have peace with Him now, and to live with Him forever.</p>
${v('John 3:16', 'For God so loved the world that He gave His one and only Son, that everyone who believes in Him shall not perish but have eternal life.')}
${v('John 10:10', 'I have come that they may have life, and have it in all its fullness.')}
${v('Romans 5:1', 'Therefore, since we have been justified through faith, we have peace with God through our Lord Jesus Christ.')}
<p class="gn-turn">So why do so many people never know that peace?</p></li>

<li><h2><span class="gn-n">2</span>Our sin separates us from God</h2>
<p>God made us able to choose, and we have all chosen our own way instead of His. The Bible calls that sin: doing what God forbids and failing to do what He asks, in thought, word and deed. It isn’t only what other people do. It is true of every one of us, and it cuts us off from a holy God.</p>
${v('Romans 3:23', 'For all have sinned and fall short of the glory of God.')}
${v('Isaiah 59:2', 'But your iniquities have built barriers between you and your God, and your sins have hidden His face from you, so that He does not hear.')}
${v('Romans 6:23', 'For the wages of sin is death, but the gift of God is eternal life in Christ Jesus our Lord.')}
<p>People try to cross that gap in many ways: being good, being religious, doing more good than bad. None of them reaches God, because none of them removes the sin itself.</p>
<p class="gn-turn">There is only one bridge.</p></li>

<li><h2><span class="gn-n">3</span>Jesus Christ died and rose again to bring us to God</h2>
<p>God did for us what we could never do. His Son, Jesus Christ, lived the perfect life we haven’t lived and died on the cross in our place, taking the penalty our sin deserved. Three days later He rose from the dead, proving that the debt was paid and that death is beaten.</p>
${BRIDGE}
${v('Romans 5:8', 'But God proves His love for us in this: While we were still sinners, Christ died for us.')}
${v('1 Corinthians 15:3–4', 'Christ died for our sins according to the Scriptures, … He was buried, … He was raised on the third day according to the Scriptures.')}
${v('1 Peter 3:18', 'For Christ also suffered for sins once for all, the righteous for the unrighteous, to bring you to God.')}
${v('1 Timothy 2:5', 'For there is one God, and there is one mediator between God and men, the man Christ Jesus.')}
<p class="gn-turn">But knowing this isn’t enough. Each of us has to respond.</p></li>

<li><h2><span class="gn-n">4</span>Receive Christ by turning to Him in faith</h2>
<p>Salvation is a gift. You can’t earn it, and you don’t have to clean yourself up first. You receive it by trusting Jesus Christ as your Savior and following Him as your Lord.</p>
${v('Ephesians 2:8–9', 'For it is by grace you have been saved through faith, and this not from yourselves; it is the gift of God, not by works, so that no one can boast.')}
${v('John 1:12', 'But to all who did receive Him, to those who believed in His name, He gave the right to become children of God.')}
${v('Romans 10:9', 'That if you confess with your mouth, “Jesus is Lord,” and believe in your heart that God raised Him from the dead, you will be saved.')}
<p>Receiving Christ means:</p>
<ul class="gn-list">
<li><strong>Admit</strong> that you are a sinner and can’t save yourself.</li>
<li><strong>Repent</strong>: be willing to turn from your sin and turn to God (Acts 3:19).</li>
<li><strong>Believe</strong> that Jesus died for your sins and rose from the dead.</li>
<li><strong>Trust and follow</strong>: put your whole trust in Him, and ask Him to be the Lord of your life.</li>
</ul></li>
</ol>

<section class="gn-pray">
<h2>Will you trust Jesus Christ today?</h2>
<p>No particular words save anyone. God saves those who turn to Christ in faith. But if this is the desire of your heart, you can tell Him so in your own words, or with a prayer like this one:</p>
<blockquote class="gn-prayer"><p>God, I know that I have sinned against You, and I can’t make myself right with You. Thank You for loving me. I believe that Jesus died on the cross for my sins and that You raised Him from the dead. I turn from my sin, and I put my trust in Jesus alone to forgive me and save me. Jesus, I receive You as my Savior and my Lord. Help me to follow You from this day on. Amen.</p></blockquote>
${v('Romans 10:13', 'Everyone who calls on the name of the Lord will be saved.')}
</section>

<section class="gn-next" id="next">
<h2>If you have trusted Christ</h2>
<p>God keeps His promises. If you have turned to Christ in faith, your sins are forgiven and you belong to Him, not because of how you feel today, but because of what He has said.</p>
${v('1 John 5:13', 'I have written these things to you who believe in the name of the Son of God, so that you may know that you have eternal life.')}
<p>Here is how to grow in your new life:</p>
<ul class="gn-list">
<li><strong>Read the Bible every day.</strong> Start with the Gospel of John. You can <a href="/study/?ref=John%201">read it in the Study Tools</a>, or have a series of lessons come to your inbox with a <a href="/subscribe/">reading plan</a>.</li>
<li><strong>Pray.</strong> Talk with God about everything: thanks, needs, worries and sins to confess.</li>
<li><strong>Find a church.</strong> Join a church that believes and teaches the Bible, where you can worship, learn and serve with other believers.</li>
<li><strong>Be baptized.</strong> Follow Christ in believer’s baptism as a public testimony of your faith (Matthew 28:19–20; Romans 6:4).</li>
<li><strong>Tell someone.</strong> Let a Christian friend or a pastor know about your decision, and share the good news with others.</li>
</ul>
<h2>If you still have questions</h2>
<p>That’s all right. Keep reading. The Gospel of John was written so that its readers might believe (John 20:31). Bring your questions to God honestly, and talk with a pastor at a Bible-believing church near you. The <a href="/lessons/">lessons</a> on this site walk through the Bible a passage at a time.</p>
</section>

<p class="muted small gn-src">Scripture quotations are from the Berean Standard Bible (public domain).</p>
</article>`;
}
