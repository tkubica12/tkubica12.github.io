---
format_version: 1
title: "Vánoční tokeny a budoucnost software"
eyebrow: "AI, předplatné a software na míru"
subtitle: "Napsal jsem si vlastní chess.com. Myslím, že by mě vyšlo levněji si ho předplatit. Ale jak dlouho ještě?"
slug: vanocni-tokeny-a-budoucnost-software
date: 2026-12-23
language: cs-CZ
status: experimental
published: true
canonical_url: "/2026/vanocni-tokeny-a-budoucnost-software/"
agent_friendly:
  source: "source.md"
  caveman: "caveman.md"
design:
  theme: simple-neutral
  density: presentation
---

Chci vám nasdílet pohled někoho, kdo ve své práci má víceméně k dispozici (s hvězdičkou a tak) tokeny v řádu tisíců dolarů měsíčně, aby mohl nejen pracovat, ale rozvíjet schopnosti svoje i svěřených zákazníků. Nejsou to statisíce jako u jiných, ale také ne desítky, jak je často běžné.

Ceny, o kterých mluvím, jsou v „enterprise“ pojetí, tedy reálné náklady na naši spotřebu, bez dotace. Nemluvím o [consumer subskripci](/2026/subskripce-ve-svete-ai/), kde řekněme za 200 USD spotřebujete tokeny, za které byste podle ceníku API zaplatili 5 000 USD, a firma na vás klidně může prodělávat.

No a kdybyste mi chtěli dát pod stromeček roční předplatné chess.com nebo za stejné peníze tokeny, co myslíte, že bych si vybral?

::: group id="tom-suite" title="Co s těmi tokeny dělám?"

::: card number="01" title="TomSuite"

V posledních pár měsících jsem se pustil do věcí, kterým pracovně říkám TomSuite. S GitHub Copilotem jsem si napsal [TomLook](https://github.com/tkubica12/ai-outlook) (vlastní Outlook, tedy hlavně tu část s kalendářem), [Tomas Commander](https://github.com/tkubica12/TomasCommander) (souborový commander), [alternativu k chess.com](https://github.com/tkubica12/tomchess), [Audio Switcher pro Windows](https://github.com/tkubica12/audio-switcher) (lepší práce s input a output zařízeními), [VoicePrompt](https://github.com/tkubica12/cot-voice-recorder) (hlasové nahrávání, které funguje, jak má, neokrádá mě na subskripci, je kvalitní a přitom brutálně jednoduché a ne, nikdy nebude mít další dementní funkce, které nepotřebuji), Knowledge Studio, [TomTeams](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure/chat-simulator) (simulátor Teams chatu pro testování agentů) a tak podobně.

Mimochodem zkuste si u svého oblíbeného dodavatele software prosadit, aby vám ze svého produktu tři čtvrtiny funkcí vyhodil a k tomu přidal to, co potřebujete pro sebe. Jeden příklad za všechny - v Outlooku máte často schůzky online, ale některé jsou u zákazníka. U těch potřebujete blocker na přejezd! Tohle vám TomLook nabídne jednoduše na pravé tlačítko nebo při vytváření schůzky. Dám přidat blocker na přesun, jen si vyberu, jestli 30 minut nebo kolik, a udělá mi to před schůzkou i po ní. To fakt chci jen já? No nic, už to mám, tak dobrý.

Kromě toho mám výborný web a systém na naše rodinné poznávací dovolené, kdy jsme každý den někde jinde, řešil jsem osobního Hermes agenta pro každého člena rodiny včetně custom řešení pro bezpečnost a připravoval bezpočet demo scénářů pro pracovní věci (třeba [agent-demos](https://github.com/tkubica12/agent-demos), [GitHub Copilot Demo](https://github.com/tkubica12/gh-copilot-demo), [Copilot CLI v Azure Container Apps Sandboxes](https://github.com/tkubica12/aca-sandbox-copilot), [AI Workflow Orchestration](https://github.com/tkubica12/azure-ai-workflow-orchestration), [GitHub Loop Engineering workshop](https://github.com/tkubica12/github-loop-engineering) nebo [Foundry workshop](https://github.com/tkubica12/foundry-workshop)).

Je šokující, jak málo bývá u osobních botů zabezpečené třeba napojení e-mailu a jak se řeší human in the loop. Chci, aby mi agent zjistil, jestli už mi do boxu dorazil vánoční dárek. Potřebuje k tomu znát i PIN pro jeho vyzvednutí? A co je mi platné, že má do e-mailu jen read-only přístup, když si v něm může přečíst odkaz pro změnu hesla a pokud ho někdo přes prompt injection donutí ho sdělit, mám problém u systémů co nepoužívá moderní MFA přes passcode, stačí jim kód nebo magic link. Koukněte na můj [agent-mail-guard](https://github.com/tkubica12/agent-mail-guard), který to řeší alespoň o trochu lépe. Když se zeptám, kolik mám zaplatit za elektřinu, tak se mě přece agent nemusí ptát, jestli smí otevřít fakturu. On to PDF vůbec nedostane. Text z něj vytáhnu v izolovaném procesu bez přístupu k síti, z HTML e-mailu udělám Markdown a agent vidí jen textový výstup. V HTML i PDF se totiž může schovávat ledacos. A protože prompt injection může být klidně i v tom textu, používám na její detekci ještě lokálně běžící model [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/main/REFERENCE.md#horizon).
:::

::: card number="02" title="Když mě něco zajímá, udělám si demo"

Moje workflow, když se objeví nějaký zajímavý projekt, technologie, produkt, není si o tom něco přečíst nebo najít prezentaci, ale udělat kompletní demo, díky kterému to pochopím.

Tak třeba když mě zajímá, jaký je rozdíl mezi Azure Logic Apps a Durable Task SDK s Durable Task Schedulerem, můžu si najít nějakou srovnávací tabulku. Nebo si [v obojím naimplementuju vyřízení stejné objednávky](https://github.com/tkubica12/azure-ai-workflow-orchestration).

Každá, i drobná, myšlenka dnes dokáže být uspokojena. Možné je úplně všechno. Co třeba kalkulačka pro výpočet scénářů self-hosted modelů - různé modely, kvantizace, různé hardwarové sestavy, testovací scénáře? Místo drobné úvahy research, výpočty, testy a interaktivní kalkulačka.

A co si udělat harness arénu? Tu jsem zatím nezveřejnil, ale koukněte na [jiný můj pokus v agent-demos](https://github.com/tkubica12/agent-demos/tree/main/agent-harness-comparison). Tam jsem vzal jednu aplikaci na research a zkoušel, jak se bude chovat, když pod ní vyměním harness (LangChain Deep Agents, Microsoft Agent Framework, GitHub Copilot SDK nebo Pi). Hluboce řešit bezpečnost AI a vyzkoušet věci jako [OpenShell](https://github.com/ai-openshell/openshell), [Agent Sandbox v Kubernetes](https://github.com/kubernetes-sigs/agent-sandbox), [Agent Substrate](https://github.com/agent-substrate/substrate), [Agent Governance Toolkit](https://opensource.microsoft.com/blog/2026/04/02/introducing-the-agent-governance-toolkit-open-source-runtime-security-for-ai-agents/) a další zajímavosti? Nebo srovnat decision modely?

Objeví se [OpenAI Skydive](https://openai.com/index/meet-skydive/) (nová generace interakce mezi člověkem a počítačem) a někdo to hned udělá jako open source projekt [Opensky](https://github.com/saadkamal/opensky). Zajímavé, ale v jeho projektu mi pár věcí nevyhovuje (neexperimentuje s decision modely, nepoužívá MAI modely pro přepis). Tak počkám, až to tam doplní, nebo si uděláme lehký fork jménem [Tomputer](https://github.com/tkubica12/tomputer) a nad ním experimentujeme? Jasně že to druhé.
:::

:::

::: group id="za-co-platim" title="Proč bych si tedy ještě nějaký software kupoval?"

::: card number="03" title="Kolik mě stojí jedna prohraná partie?"

Není problém udělat si pro sebe vlastní chess.com, ale dnes je asi levnější si to koupit jako SaaS než utratit vlastní tokeny za výrobu platformy a pak za LLM pro rozbory partií. Samozřejmě jsem si nenaprogramoval několik milionů lidí, kteří se mnou budou hrát. A to je další věc - **network effect**. Když si chci teď hned zahrát pětiminutovou partii s někým zhruba stejně silným, půjdu i nadále na platformu, kde ti lidé jsou! Na to jsem si TomChess nepsal. Ale já si chci zahrát proti počítači, nechat si vysvětlit, jakou blbost jsem udělal, vrátit se do té situace a zkusit si to zahrát jinak. Trénovat budu ve svém.

Pokud si můj software pořídí dalších tisíc lidí, můžu mezi ně krásně rozpustit náklady na jeho vývoj. Jenže každý z nás udělá v té partii nějakou úplně jinou blbost a každému ji musím vysvětlit zvlášť. **Tyhle tokeny už mezi tisíc lidí nerozpustím.**

No a musí mi vůbec LLM rozebírat šachovou partii? V mém TomChess počítá varianty Stockfish, kód ověřuje, co se na šachovnici stalo, a LLM z toho udělá věty, kterým rozumím.

Dřív byla hodnota v tom to napsat. To dnes vidím, že problém prostě není. Ale zatím je pořád hodnota v tom to napsat a použít víckrát, optimalizovat to, najít výnosy z rozsahu a obchodní model. A pak je tu ten network effect - čím víc vás na té platformě hraje, tím je pro mě zajímavější tam hrát taky.

To je jedna myšlenka, ale hned ta další je - **jak dlouho to tak bude?**
:::

::: card number="04" title="Jak dlouho vám vydrží náskok?"

Podívejte se, do čeho všeho se pustili lidé z [ArtCraftu](https://getartcraft.com/apps). Úprava fotek, vektorová grafika, střih videa, CAD, tabulkový procesor. A to „hned“ u Opensky výše myslím docela doslova. OpenAI oznámilo Skydive 14. prosince a [Opensky 0.3.0](https://github.com/saadkamal/opensky/releases/tag/v0.3.0) má na GitHubu datum vydání 14. prosince (v UTC). Dnes, 23. prosince 2026, má [Opensky](https://github.com/saadkamal/opensky) 7 652 hvězdiček a v hlavní větvi [842 commitů](https://github.com/saadkamal/opensky/commits/main/).

Zkopírovat váš nápad? To už vůbec není problém! Neříkám, že máte do druhého dne Photoshop se vším všudy (to zabere dny tři - ale ano, specializované modely v cloudu, které potřebujete natrénovat a které jsou tak velké, že na vašem počítači stejně nepoběží, to jsou věci, které není snadné dohnat). Jenže já taky nepotřebuji Photoshop se vším všudy. Stačí mi, když do druhého dne budu mít těch pár věcí, kvůli kterým si ho platím. **A těch pár věcí, kvůli kterým si ho platíte vy, může být úplně jiných.**
:::

::: card number="05" title="Zaplatil bych právníkovi za dokument, který mi vygenerovala AI?"

Výhoda, která zbývá, je v dlouhodobé kvalitě a důvěryhodnosti. Něco jiného je upravovat fotky a něco jiného je přes AI podávat daňové přiznání - tam chyba může znamenat dost peněz, natož pak u smluv a zásadních právnických rozhodnutí.

Neříkám, že AI to nezvládne - naopak, myslím si, že **AI už teď je lepší než levný právník a do roka není důvod, aby nebyla při tvorbě dokumentů lepší ve všem** (výkon před soudem je ale něco jiného - dokud je soudce člověk, máte lepší šanci s AI-asistovaným lidským obhájcem).

Představte si, že si nechám vygenerovat smlouvu v ChatGPT a současně zadám práci právnické firmě. Ta použije úplně stejný model a po kontrole mi pošle do poslední čárky stejnou smlouvu. Vyhodil jsem peníze?

Za mě vůbec ne. Mě totiž zajímá, jestli si za tou smlouvou ta firma stojí a jakou za svoji práci přebírá odpovědnost. Nechci jen lidi (což se může ukázat jako předražené a s horšími výsledky), ale AI-first právníky. Preferuji jejich práci před OpenAI nebo Anthropic, kde věřím kvalitě AI, ale ne právnickým garancím. Zatím. Tohle se vyvíjí, za rok to asi bude jinak.
:::

:::

::: group id="na-jedno-pouziti" title="Software na jedno použití"

::: card number="06" title="Proč bych to měl používat víckrát?"

Ale to, že mě vyjde levněji si ty šachy předplatit, je podle mě jen dočasné. Cena tvorby software bude i nadále klesat, takže to, že si to dělám sám pro sebe, už bude dávat ekonomický smysl.

Ale nejen to! Nebude ani nutné to udělat jednou, odladit a udržovat. Ad hoc software už technicky problém není a nebude ani finančně.

Ostatně u těch pracovních dem už to tak mám. Pokud jsem díky tomu, že jsem si aplikaci napsal, pochopil, jak to funguje, tak se mi ta investice vrátila, i kdybych ji už nikdy nespustil.

Vraťme se k té naší dovolené. Řekněme, že zítra má celý den pršet. Co z toho, co máme v plánu na příští tři dny, můžeme proházet tak, abychom na zítřek dostali věci pod střechou? Bydlíme ale každou noc jinde, na dvě místa už máme koupené vstupenky na konkrétní hodinu a nerad bych kvůli tomu najel 300 kilometrů navíc. Chci to vidět na mapě a vedle mít ty tři dny. Když myší přetáhnu návštěvu hradu z pozítří na zítřek, chci vidět, o kolik se mi změní čas v autě, jestli ještě stihneme ty vstupenky a jestli na tom hradě vůbec mají zítra otevřeno.

**Řešení, která se sama na míru upraví podle situace**, napíšou si kód a [UI speciálně pro mě](/2026/3-cesty-k-genui/), to už dnes technicky bez problémů funguje. A za malou chvilku i z pohledu financí a nákladů.
:::

::: card number="07" title="Co kdybychom si to video prostě naprogramovali?"

Co dnes dokážou modely jako Astra při generování videa použitím kódu, to je fascinující. Koukněte na [Silk](https://developers.openai.com/showcase/silk) a pak na [Strata](https://developers.openai.com/showcase/strata). Tam je zadáním začít uvnitř protonu a skončit přeletem nad obrovským datovým centrem. A všimněte si, co vlastně autor po GPT-6.3 Astra chce. Udělej mi fotorealistický interaktivní 3D svět, který poběží v browseru, **a z něj pak udělej film**.

V [Afterlight](https://developers.openai.com/showcase/afterlight) Astra simuluje proudění vody v reálném čase a v místě, kde se vlna překlápí sama přes sebe, do toho přimíchává dvě simulace, které si spočítala dopředu. No a když se mi nelíbí, odkud se na to koukám? Posunu kameru. Vždyť já tu vodu mám i z druhé strany!

Vypadá to, že vítězem tady nakonec vůbec nemusí být specializovaný model generující video difuzí (ať už v pixel space nebo v latentním prostoru), ale obecný model, který to video prostě naprogramuje. A to včetně hyperrealistického 3D.

A co hudba? Koukněte na [skleněnou harmoniku](https://developers.openai.com/showcase/glass-armonica). Tady si Astra naprogramovala i hudební nástroj, na který si můžete sami zahrát, nahrát si melodii a pouštět si ji ve smyčce. Když chci ve druhé sloce změnit basovou linku a zbytek nechat, jak je, není nakonec docela výhodné mít tu skladbu včetně jednotlivých nástrojů jako program? Proč bych na to musel mít specializovaný model, který mi difuzí vygeneruje audio?
:::

::: card number="08" title="A co když se místo koukání na film chci v tom světě projít?"

Zmínil jsem se, že jsem udělal i několik 3D světů a her? Zdrojáky zatím nemůžu zveřejnit, ale dělo se to.

Že se můžu v reálném čase pohybovat v generovaném světě, [ukazoval Google DeepMind s Genie 3](https://deepmind.google/blog/genie-3-a-new-frontier-for-world-models/) už loni. Mě na tom programování zajímá ještě něco jiného. Když v té vodě postavím hráz, tak chci, aby nejen stoupla hladina na jedné straně, ale aby na té druhé přestal fungovat mlýn. A co když autora hry vůbec nenapadlo, že tam budu chtít stavět hráz?

Můj tip? Do roka a do dne uvidíme v reálném čase generované 3D světy, kde se podle toho, co mě zrovna napadne, bude doprogramovávat i samotná hra. Gaming se tak bude dát generovat on the fly.

Co kdybychom si třeba o Vánocích s rodinou zahráli hru, která se odehrává v místech, kudy jsme letos projeli, a zápletka vychází z toho, co se nám tam přihodilo? Kolik je na světě rodin, které by si přesně tuhle hru koupily?

Jedna. A to bude stačit.
:::

:::

::: closing
Takže pod stromeček prosím ty tokeny. Ale na něco zatím i to předplatné. Jediné, co nechci, je platit někomu za to, že to dělá postaru.

Když mi kuchař připraví steak dopředu metodou sous-vide a pak ho hodí na gril, je to podvod, nebo dobrý způsob, jak perfektně trefit propečení? A když totéž za půl roku udělá robot?

Asi bude potřeba začít rozlišovat, **kdy se chci najíst a kdy chci zážitek**. V tom prvním případě ať mi klidně vaří robot. Ostatně když chci vědět, co jsem měl v té partii zahrát, zeptám se Stockfishe. Ale že bych mu fandil?
:::
