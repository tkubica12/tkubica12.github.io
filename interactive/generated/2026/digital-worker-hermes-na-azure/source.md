---
format_version: 1
title: "Jak jsem na Azure postavil digitálního kolegu, který se učí při práci"
eyebrow: "Agenti v praxi"
subtitle: "Na dva měsíce svěřím juniorovi hlídání změn v projektu. První mu ukážu já. U další chci, aby sám poznal, koho se změna týká a jestli mu má napsat."
slug: digital-worker-hermes-na-azure
date: 2026-11-24
language: cs-CZ
status: experimental
published: true
canonical_url: "/2026/digital-worker-hermes-na-azure/"
agent_friendly:
  source: "source.md"
  caveman: "caveman.md"
design:
  theme: simple-neutral
  density: presentation
---

Představte si, že chystáme uvedení produktu a na příští dva měsíce mi do týmu nastupuje junior project manager. První den mu ukážu plán, kde najde schválené změny a kdo po kom přebírá práci. „Když se něco posune, zajímá mě hlavně to, kdo kvůli tomu bude muset něco udělat jinak. Tomu můžeš napsat. Nový termín můžeš navrhnout, ale potvrdit ho smí až člověk, který za něj odpovídá.“ Stejně chci zaučit i digitálního kolegu. Vznikne z popisu role, dostane vlastní identitu a způsob práce pro tenhle projekt si může sám uložit jako skill. Nechci ho pokaždé zadávat do promptu znovu.

Řekněme, že při první změně rozešle upozornění celému týmu. Opravím ho: „Copywriter potřebuje vědět o změně slíbené funkce, ne o každém přesunu interní porady.“ O tři týdny později při pravidelné kontrole porovná schválený rozsah s podklady pro web. Jedna funkce z vydání opravdu vypadla, v návrhu stránky ale pořád je. Teď dává smysl, aby sám napsal copywriterovi do Teams: „V plánu už tahle funkce není, v textu na web ještě ano. Tady jsou oba zdroje.“ Nikdo ho zrovna neoznačil a já mu nemusel znovu vysvětlovat, proč na tom záleží.

Na „každý čtvrtek mi shrň plán“ mi stačí scheduled prompt v Copilotu. V [autopilots-on-azure](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure) zkouším něco jiného: **předat agentovi kus práce a mít možnost ho tu práci naučit**. Pojďme se podívat, co jsem pro takového kolegu postavil.

::: group id="prace" title="Komu jsem vlastně zadal práci?"

::: card number="01" title="Čtyři způsoby, jak ohlídat předání práce v týmu" default="open"

Zkusme si na jednom úkolu, který má převzít kolega, ukázat čtyři způsoby práce. Nejsou to čtyři generace, kdy ta novější činí předchozí zbytečnou.

| Komu zadám práci | Co dostanu u stejného úkolu | Co zbývá na mně |
| --- | --- | --- |
| Chatbotovi | Z poznámek mi řekne, kde chybí vlastník. | Udělat s odpovědí něco užitečného a později se zeptat znovu. |
| Workflow | Po změně stavu pošle upozornění lidem z předem určeného seznamu. | Určit pravidlo a změnit ho, když se ukáže, že upozorňuji i nesprávné lidi. |
| Osobnímu asistentovi | Na můj pokyn projde podklady, připraví tabulku, klidně i změní dokument mým jménem, pokud smí. | Obvykle řídím další úkol já; zůstává to moje práce a můj kontext. |
| Digital workerovi | Po dobu projektu sleduje domluvené zdroje. Využije mou minulou opravu, pozná, kdo kvůli změně musí upravit svou část práce, a v mezích zadání ho osloví. | Zaučit ho, vymezit pravomoci a kontrolovat, že jeho úsudek i naučený postup dávají smysl. |

Pro mě je dobrý test druhá podobná situace: **musím znovu vysvětlit stejnou věc, nebo junior podle mé minulé opravy sám změní postup?** Nejde o počet tool callů ani o to, jestli má chatové okno. Jde o to, kdo mezi interakcemi drží roli, učí se ji dělat líp a pod čí identitou potom jedná. Kategorie se mohou překrývat.

:::

::: card number="02" title="Autopilot jako služba nebo vlastní worker?"

Chci-li hotovou službu v Microsoft 365, je tu [Microsoft Autopilot](https://learn.microsoft.com/en-us/copilot/autopilot/overview), od 17. listopadu 2026 postupně dostupný ve Frontier preview. O prostředí pro agenta se stará Microsoft.

Já jsem pro demo šel cestou open source. Chci rozhodovat, kde poběží runtime, kam z mé sítě uvidí a jaké nástroje dostane. Provozuji ho v Azure a modely beru z Foundry, ale není to podmínka. Jádro, roli i skilly si můžu vzít jinam, připojit [vlastní model](https://hermes-agent.nousresearch.com/docs/getting-started/quickstart/) a Azure služby nahradit jejich protějšky.

:::
:::

::: group id="turn" title="Jak kolega dostává práci a jak se ji učí"

::: card number="03" title="Proč jsem zvolil Hermes a oddělil od něj bridge"

[Hermes Agent](https://github.com/NousResearch/hermes-agent) je open-source **harness**: vede agentovu relaci, zavolá zvolený model, provede jeho tool cally a dá mu pracovní adresář, paměť a skilly. Sáhl jsem po něm hlavně proto, že si umí z práce odnést nový postup. Nemusím kvůli tomu psát vlastní učící se smyčku. Tohle je ta část juniora, která běží v jeho sandboxu.

Teams ale potřebují zvenku dosáhnout na endpoint, i když junior zrovna spí. Proto mají před sebou **bridge neboli gateway**. Není v něm model ani jiná AI komponenta. Ověří volajícího, přečte zprávu, reakci či kliknutí v [Activity Protocolu](https://learn.microsoft.com/en-us/microsoft-365/agents-sdk/activity-protocol) a ví, kudy doručit odpověď. Na rozdíl od Hermesu nemusí mít kvůli tomu přístup k projektovým dokumentům na jeho disku. Stejným protokolem mluví [Teams i Microsoft 365 Copilot](https://learn.microsoft.com/en-us/microsoftteams/platform/toolkit/overview-agents-toolkit).

![Dvě vstupní cesty: Teams volá bridge přímo přes HTTPS. Asynchronní události, třeba když nastane čas naplánované úlohy, přicházejí ze Service Bus přes managed trigger v ACA Sandboxu. Model ani MCP nástroje se nevolají přes bridge.](/images/2026/digital-worker-routes-events.svg)

Zpráva na OnDemand portu probudí bridge. Ten přes autentizované HTTPS zavolá nativní Hermes `/v1/runs`, což probudí i runtime. **Bridge nemá přístup k modelu ani k MCP nástrojům.** Model ve Foundry volá Hermes pod managed identitou svého runtimu. U některých MCP nástrojů dnes připojení ještě řeším uvnitř runtimu; cílem je nastavit je v ACA Sandboxu mimo kontejner, aby Hermes nástroj jen použil. Výsledek pošle bridge přes Agents SDK zpět do původní konverzace. Na odpověď v Teams čekám, nikoli ale na to, až si nějaký konektor při příštím pollingu vyzvedne moji otázku.

Bridge i Hermes se mohou uspat nezávisle. Mohou také být **síťově jinde**: vstupní bridge třeba v DMZ, runtime ve VNetu s privátním DNS a cestou k internímu MCP. Demo má privátní službu pro incidenty a druhou veřejnou pro zásilky. Připojím-li tuto síť k on-prem přes VPN nebo ExpressRoute, můžu stejným vzorem připojit nástroj nad vlastním systémem.

Oddělené jsou i životní cykly. Změna v doručování karet nevyžaduje měnit juniorovu roli; nová verze Hermesu zase nevyžaduje nového kolegu v Teams. Technicky by jeden bridge mohl směrovat provoz i k více agentům. [V demu má ale každý worker vlastní bridge](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0014-per-worker-agent365-blueprints-and-bridges.md). Nemusím tak společnému routeru svěřit rozhodnutí, čí identita smí otevřít čí pracovní prostor.

:::

::: card number="04" title="S juniorem se potkávám tam, kde pracuje tým: v Teams"

Nemusím otevírat další aplikaci. Junior má v Microsoft Agent 365 vlastního **Agent Usera**. Když ho zaučuji, napíšu mu v 1:1 chatu. Když řešíme, kdo má na čí práci navázat, můžu ho v týmovém kanálu označit `@Hermes` a [odpoví v původním vlákně](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/DEPLOYMENT.md#deployed-checks), kde jeho odpověď vidí i ostatní. A nemusím vždycky začínat já: přes Teams nástroj umí pod svou identitou oslovit konkrétního člověka. Právě tak bych řešil zprávu copywriterovi.

Jak poznám, že mě slyšel? U podporovaného skupinového požadavku přidá **bridge** hned 👀: „převzal jsem to“. Nemusí čekat, až se probudí Hermes a model něco vygeneruje. Po dokončení nebo chybě oči sundá; v osobním a skupinovém chatu umí ukázat i psaní. Pak je tu jiný druh reakce: **Hermes sám** může dát 👍, když souhlasí, ❤️ na pochvalu nebo 😮, když se dozví něco nečekaného. Vybírá z podporovaných reakcí podle významu sdělení, bridge jeho volbu provede. A někdy je nejlepší reakce `NO_RESPONSE` a nechat kolegy pokračovat.

Identitu používám i mimo chat. U dokumentu může přijít notifikace na zmínku v komentáři; odpověď patří do komentáře. U e-mailu má přijít jedna odpověď e-mailem, ne e-mail od Hermesu a ještě kopie od bridge v Teams. Oddělit význam reakce od jejího [doručení konkrétním kanálem](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0002-teams-event-routing-and-reactions.md) se vyplatilo už tady.

:::

::: card number="05" title="Tři úrovně učení: po rozhovoru, napříč projektem a mezi juniory"

Ze stejné role v Gitu můžu vytvořit dva juniory. Na začátku mají stejné skilly, ale každý má vlastní historii a vlastní `/data/hermes`. Když jednoho opravím, chci, aby si to zapamatoval **on**. Jestli jsem právě objevil lepší postup pro všechny, je úplně jiné rozhodnutí.

![Rozhovor i Dreaming mohou změnit postup jednoho juniora. K dalšímu se dostane jen vybraný skill po schválení vlastníkem, review v Gitu a vydání nové verze role.](/images/2026/digital-worker-learning.svg)

### 1. Jeden rozhovor: junior si opraví postup

„U tohoto projektu uváděj termíny v pražském čase“ je preference do paměti. „Při revizi webu porovnej slíbené funkce se schváleným plánem a ozvi se autorovi jen tehdy, když se textu změna týká“ je postup do projektového skillu. Hermes umí obojí nativně: už během práce nebo při následné reflexi na pozadí může upravit paměť či přes `skill_manage` zapsat `SKILL.md`. Postup ho můžu také přímo naučit přes `/learn`. Až otevřu nový chat přes `/new`, starý rozhovor nepotřebuje: příslušný skill si načte, když ho potřebuje. [Rozdíl mezi pamětí a skillem se dá vyzkoušet v demu](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/DEMO.md#2-memory-versus-skills). Mění se pracovní návod, ne váhy modelu.

### 2. Několik rozhovorů: proč má smysl Dreaming

V jednom chatu nebylo jasné, kdo má úkol převzít, ve druhém jsme převzali termín z poznámek, který nikdo nepotvrdil. Teprve vedle sebe vypadají jako dobrý důvod přidat do kontroly otázku „kdo převzetí potvrdil a na kdy?“. K tomu mám vlastní plánovanou úlohu `system.dream`. Service Bus ji probudí a v **nové relaci Hermesu** se spustí můj [role skill `dream-reflection`](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/blueprints/junior-project-manager/skills/role/dream-reflection/SKILL.md). Má projít několik nedávných relací a jejich výsledky, porovnat je s existujícími skilly a rozhodnout, jestli něco chybí. Plánování a zadání reflexe jsou moje integrace; historii, paměť a nástroje pro změnu skillů poskytuje Hermes. Dreaming nemusí uložit vůbec nic a sám nic neposílá ostatním workerům.

### 3. Více juniorů: co smí ven v Learning Packetu

Kontrola potvrzeného příjemce by se hodila i dalším týmům. Naopak komu u nás napsat kvůli textu na web, to je jejich věc. Proto jsem mezi lokální učení a sdílenou roli přidal [Learning Packet a lidské review](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0010-candidate-improvements-and-collective-learning-review.md). Vlastník v osobním chatu otevře `/learning`, prohlédne si diff a může změnu vrátit, nechat soukromě nebo označit ke sdílení. Teprve schválený a podepsaný packet předá přesnou verzi zobecněného skillu k posouzení. Neobsahuje původní chaty, soubory ani osobní paměť. Pokud změna obstojí v review v Gitu, dostanou ji další junioři při přechodu na nové vydání role. Podpis dokládá, odkud změna přišla, ne že je dobrá.

:::
:::

::: group id="cas" title="Dvouměsíční role nepotřebuje dva měsíce běžící počítač"

::: card number="06" title="Scale to zero: kdo juniora vzbudí na další kontrolu?"

U agentů se dobře počítají tokeny. Jenže můj junior kromě modelu potřebuje i **vlastní počítač**: tam čte dokumenty, spouští nástroje a mění své skilly. Kvůli izolaci nechci tisíc juniorů se soukromými pracovními adresáři v jednom procesu. Ale ani nechci platit tisíc běžících počítačů v noci, když žádný z nich nemá co dělat. V ACA Sandboxu můžu každému nechat jeho pracovní prostor, mezi úkoly jeho počítač hibernovat a za CPU a RAM zastaveného sandboxu neplatit.

Teď teprve přijde na řadu práce naplánovaná na čtvrtek. Junior má zkontrolovat, kdo má převzít který úkol a do kdy, a dát výsledek **do stejného vlákna**, ale timer v uspaném procesu nezazvoní. Nechci ani zakládat cloudový job na každé „ozvi se za týden“. Proto jsem cron z Hermesu nevyhodil celý: **Hermes ví co a kdy; Service Bus hlídá, že někdo zazvoní.**

![Hermes uloží zadání a naplánuje jediný příští termín. Mezitím spí; konektor ho přes bridge probudí a výsledek se vrátí do původního vlákna.](/images/2026/digital-worker-wakeup.svg)

Nativní cron si uloží zadání v home workera. Bridge předem sváže relaci s ověřenou konverzací, aby si model nemusel vymýšlet adresáta. Můj `CronScheduler` provider pošle do fronty daného workera **jedinou scheduled message pro nejbližší výskyt**. V ní je typ, identifikace workera a jobu, revize a čas. Žádný prompt, příloha, výsledek ani token. Uživatel může úlohu změnit či zrušit; i kdyby starý budík závodil se zrušením, jeho revize už nesedí.

Až zpráva dozraje, vyzvedne ji spravovaný konektor **mimo oba spící procesy**. Zavolá oddělený autentizovaný OnDemand vstup bridge. Zpráva je zatím zamčená (PeekLock), ne smazaná. Bridge udržuje zámek, worker ověří výskyt, provede práci a výsledek doručí přes uloženou vazbu. Trvalý záznam o provedení a doručení rozhoduje, na co se dá při opakované dodávce navázat. Teprve úspěšně zpracovaná položka se potvrdí; u opakování se naplánuje další termín. Polling konektoru může probuzení posunout, takže si z toho neudělám hodiny pro řízení výrobní linky.

Tohle je můj **společný trigger pro asynchronní integrace**: uživatelský cron, noční reflexe a pozdější pokus o zápis zamčeného dokumentu. Poslední případ je obyčejný stavový automat, takže neplatím další inferenci za otázku „už můžu zapsat?“. Stejným způsobem bych mohl reagovat na změnu v databázi nebo na webhook, který ohlásí nové issue na GitHubu či nový work item v Azure DevOps. Tyhle integrace v demu nemám: pro každou bych přidal adaptér, který pošle do Service Busu zprávu s polem `type`, a na straně příjemce obsluhu daného typu události. Interaktivní chat ve frontě není. Nejasný externí účinek patří k prověření do dead-letter queue, ne do nekonečného opakování. [Rozhodnutí o plánování a chybových stavech](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0015-service-bus-backed-hermes-cron.md)

:::

::: card number="07" title="Proč ACA Sandbox, když bych mohl spustit kontejner?"

Každý worker dostane [vlastní izolovanou microVM](https://learn.microsoft.com/en-us/azure/container-apps/sandboxes-overview#architecture), ne jen další adresář vedle jiného workera. Uvnitř jsou jeho procesy, paměť a disk; síťový provoz prochází přes proxy platformy **vně** téhle hranice. Můžu tedy nezávisle řešit dvě otázky: jak rychle juniorův počítač uspat a probudit a co z něj smí ven. Nejdřív to probouzení.

„Běží to v kontejneru“ ještě neříká, co zaplatím mezi dvěma zprávami a jak dlouho budu po probuzení čekat. U mě Hermes při startu kromě Pythonu a pluginů objevoval jedenáct MCP serverů. V [měření ve Sweden Central](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0022-memory-suspend-with-native-backups.md#evidence) na 2 vCPU a 2 GiB se virtuální stroj probudil za méně než sekundu. Jenže od probuzení z **Disk** do připravenosti Hermes API to bylo **17–25 s**, zatímco z **Memory 1,5–2,7 s**. To není čas odpovědi modelu; je to čas, než mu vůbec můžu zadat práci.

Proto používám Azure Container Apps Sandboxes s OnDemand porty a po pěti minutách nečinnosti nechám sandbox **hibernovat**. Platí pro gateway, runtime i oba ukázkové MCP servery. [Dokumentace rozlišuje dva režimy](https://learn.microsoft.com/en-us/azure/container-apps/sandboxes-overview#lifecycle-states): `Disk` zachová jen disk, takže Hermes při startu znovu načítá pluginy a hledá MCP servery. `Memory` uloží do snapshotu disk i obsah RAM a sandbox se zastaví. Po obnovení běží stejný proces dál tam, kde skončil.

Co když ale Hermes dvacet minut pracuje a z Teams mezitím nepřijde ani zpráva? Odchozí volání modelu ani práce na CPU nevynulují pětiminutový časovač nečinnosti. Proto můj [keepalive v Hermesu](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/runtimes/hermes/runtime_keepalive.py) sleduje, kdy skutečně běží volání modelu nebo nástroje. Dokud je taková operace aktivní, posílá zhruba jednou za minutu `GET /health` na vlastní adresu přes HTTPS vstup sandboxu. Platforma tak vidí příchozí požadavek; volání na `localhost` by neviděla. Po skončení poslední operace požadavky přestanou a sandbox může zase hibernovat. Aby ho zaseknuté volání nedrželo vzhůru celou noc, platí pro jednu operaci limit 30 minut.

*Scale to zero* se tady týká nečinného CPU a RAM, ne celé faktury. Storage, Service Bus, registr a monitoring nezmizí.

Probuzení stejného procesu ale **není záloha**. Hermes má lokální SQLite a jednoho zapisovatele; živou databázi jsem nedal na blobový mount. Při změně home vzniká přibližně jednou za minutu konzistentní nativní backup, hotový archiv se publikuje na Blob volume. Nový prázdný runtime při náhradě sáhne po posledním platném archivu pro téhož workera. Při plánované výměně pořídím ještě poslední zálohu, při havárii mohou poslední změny chybět. I journal bridge má svůj checkpoint. Tím můžu oddělit životnost **procesu**, **pracovního stavu** a **identity**; smazání celé Sandbox Group ovšem smaže i její volume.

:::

::: card number="08" title="Co patří za hranici sandboxu: nástroje, secrets a síť"

„Přečti stav interních incidentů a k nim veřejně dostupnou evidenci zásilek.“ Na tomhle úkolu se mi pěkně oddělily tři věci. **Síť:** incidents MCP je přístupný privátně, shipments MCP přes veřejné HTTPS. **Identita:** oba nástroje autorizují pracovního agenta, ne posledního člověka, který ho zmínil. **Model:** Foundry inference používá managed identity runtimu. Veřejná adresa nedělá z dat veřejná data a privátní DNS není oprávnění.

U vlastních MCP se managed identity federuje přes blueprint na **Agent Identity**. Pro pracovní Microsoft 365 operace potřebuju něco jiného: delegovaný token pevně daného **Agent Usera**, třeba pro jeho dokumenty. To není přeposlání mého osobního tokenu. Dnes v runtime běží lokální loopback adaptér, který tokeny získá a obnoví; gateway není na cestě od Hermesu k MCP. Proč to ještě řeším sám? App-only token managed identity nevyjadřuje téhož uživatele a lidská connection není identita autonomního juniora. [ADR o identitách](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0012-mcp-identity-and-governance.md) popisuje i alternativy, které jsem kvůli tomu nezvolil.

**Můj cílový stav** je dostat správu secrets, autentizaci MCP a vynucení egress politiky úplně mimo Hermes. Worker dostane schopnost zavolat konkrétní nástroj, ne jeho dlouhodobý klíč. Sandbox pro to nabízí [egress pravidla, allowlisty a injekci hlaviček ze secretu či managed identity](https://learn.microsoft.com/en-us/azure/container-apps/sandboxes-egress-policies). Platformní konektor už používám pro probouzení ze Service Bus. To ale neznamená, že jsem do konektorů přestěhoval všechny MCP identity nebo že dnešní runtime nepracuje s žádným citlivým údajem. Striktní egress s výchozím zákazem konkrétně používám u generovaných aplikací. U dalších integrací bych začínal otázkou „čí oprávnění nástroj uvidí?“, ne „kam dám API key?“.

:::
:::

::: group id="vysledek" title="Co po juniorově práci zůstane týmu"

::: card number="09" title="Soubor v chatu není totéž co změna původního dokumentu"

Pokud chci jen jednorázový přehled toho, kdo na čem dál pracuje, může mi stačit příloha. Ve volitelném režimu pro generované soubory Hermes vytvoří skutečný DOCX nebo UTF-8 TXT ve vyhrazeném adresáři tohoto běhu. Runtime soubor uzavře, vystaví jeho identifikátor, velikost a hash; bridge ověří rozsah i obsah a předá **bajty** přes konektor. Žádné „hotovo, stáhni si `/tmp/report.docx`“ z cizího kontejneru. Výstup má omezenou životnost, nejvýš tři soubory po 10 MiB. Opačným směrem lze zpracovat přiložené DOCX/TXT v privátním tahu bez učení z příloh. [Kontrakt pro soubory](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/bridge/generated_files.py)

Ale řeknu-li „uprav termín **v původním sdíleném Wordu**“, poslat nový soubor znamená nesplnit zadání. Přišel bych o návaznost odkazů, komentářů a historie. Work IQ MCP používám pro objevování dokumentů a spolupráci, pro přesně řízené čtení a zápis původní položky používám Graph pod Agent Userem. Worker soukromě stáhne dokument, najde správný odstavec podle obsahu, provede změnu, ověří význam i strukturu Open XML a zkusí publikovat se zdrojovým **ETagem**. Mezitím jste soubor upravili vy? Moje starší verze vás nepřepíše; změnu lze znovu aplikovat na aktuální text, jen pokud stále sedí její cíl.

Při zámku nabídnu v kartě dvě poctivé volby: **zkoušet dál originál**, nebo **poslat výslovně sdílenou kopii**. První volba používá deterministické pokusy přes Service Bus. Pokud ani do 24 hodin zápis neprojde nebo už změnu nejde bezpečně přenést, přijde také kopie, jasně označená jako kopie. [Jak je řešené publikování a konflikt](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0019-durable-document-publish-and-interactive-choice.md)

:::

::: card number="10" title="Od potvrzení po interaktivní plánovač: Adaptive Cards a HTML widgety v chatu"

**Adaptive Card** volím tam, kde na kliknutí opravdu záleží. Třeba „zkoušet dál originál“ má přesně definovaný účinek. Model může navrhnout čitelný obsah, ne si vymyslet ID operace a callback, který ji schválí. Bridge sestaví známou akci, ověří člověka, konverzaci a platnost a dvojklik neprovede tutéž operaci dvakrát. Pro informační kartu naopak nepotřebuji obětovat všechnu volnost formátování.

**HTML widget** bych zvolil pro „ukaž, co se změní, když posuneme termín“. To si chci zkusit hned, bez nové inference při každém posunu. Hermes má mnou přidaný skill `teams-html-widget`: generuje HTML, CSS a JavaScript, bridge přidá handshake a hlášení velikosti pro hostitele. Posílá ho jako zprávu `extendedmarkdown` s blokem `html-widget`, ne jako přílohu nebo veřejný web. Výpočet a filtrování běží v izolovaném iframe bez volného síťového přístupu. Teprve explicitní výběr se může vrátit přes `autopilot.widget.submit` do původní relace. Platí 30 minut, nejvýše pro jedno pokračování; není to pravomoc nakupovat ani spustit libovolný nástroj.

Tady mám i méně suchý příklad než přehled úkolů. [V reálném 1:1 chatu Teams ve webovém Chrome](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/DEPLOYMENT.md#generated-html-widgets-and-hermes-selections) Hermes vygeneroval plánovač výletu. Po přepnutí na čtyři lidi, rozpočet 5 000 Kč a kulturu widget sám přepočítal cenu na 3 100 Kč. Po odeslání výběru Hermes ve stejném chatu spočítal 775 Kč na osobu a 1 900 Kč rezervu. Tlačítko tedy neskončilo jen animací. Tohle mám ověřené v osobním chatu ve webovém klientovi, ne na mobilu, desktopu nebo v kanálu.

:::

::: card number="11" title="Aplikace pro celý tým: vlastní sandbox nebo Copilot Managed Runtime?"

Řekněme, že copywriter už nechce pokaždé hledat zprávu v chatu. Chce si kdykoli otevřít přehled změn, vyfiltrovat ty, které se týkají webu, a stejný odkaz poslat kolegyni. To už není widget pro jeden rozhovor. Potřebuji aplikaci s vlastní adresou a rozhodnutí, **kdo ji smí otevřít**. Vyzkoušel jsem dvě cesty.

### Vlastní kontejner: přihlášení neprogramuje agent

V [implementaci v repozitáři](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/adr/0020-adaptive-cards-generated-web-apps-and-mcp-apps.md) Hermes napíše a otestuje kód. Gateway aplikaci nasadí do samostatného child Sandboxu, **ne** do toho, kde junior drží své pracovní soubory. Na vstupu nastaví Entra přihlášení a povolené účastníky. Když kolegyně otevře URL, nejprve ji ověří platforma na OnDemand portu; až potom přijde požadavek ke kódu aplikace. Nemusím věřit tomu, že junior v každé vygenerované aplikaci bezchybně napíše login. Oprávnění k jednotlivým datům tím samozřejmě nezmizela.

Prohlížeč jde přímo na aplikaci, ne přes model. Odchozí síťový provoz je ve výchozím stavu zakázaný. Po pěti minutách nečinnosti se aplikace uspí, standardně se 24 hodin po uspání smaže; vlastník ji kartou prodlouží nebo smaže bez další inference. Stejný web bych mohl spustit třeba ve vlastním Kubernetes. Musel bych ale sám zařídit srovnatelnou izolaci, přihlášení před aplikací i její životní cyklus.

### Copilot Managed Runtime: web jako interní aplikace v Microsoft 365

Pokud jde o interní jednostránkovou aplikaci, můžu předat vlastní sestavený web do [Copilot Managed Runtime](https://learn.microsoft.com/en-us/microsoft-365/copilot-managed-runtime/architecture). Nemusí ho napsat Microsoft Copilot Code, klidně to může udělat Hermes a přes SDK publikovat. Přihlášení uživatelů přes Entra, načtení aplikace a pravidla tenantu pro konektory a sdílení řeší spravovaný hostitel. Administrátor aplikaci [vidí v inventáři Microsoft 365](https://learn.microsoft.com/en-us/microsoft-365/copilot-managed-runtime/overview). Ve svém tenantu jsem samostatně ověřil publikování a sdílení vlastní aplikace.

Za mě rozhoduje výsledek: pro interní web nad schválenými M365 konektory dává smysl provoz přenechat Microsoftu. Když potřebuji vlastní serverový proces, privátní síť nebo chci kód provozovat i jinde, volím kontejner. Ani jedna možnost ze mě nesnímá rozhodnutí, komu dám přístup a kdo aplikaci převezme, pokud přežije původní projekt.

:::
:::

::: group id="simulator" title="Jak si to vyzkoušet"

::: card number="12" title="Nemám práva správce v Teams. Co si můžu vyzkoušet i tak?"

Kvůli otázce „když kliknu na kartu, vrátí se odpověď do správného vlákna?“ se mi nechce začínat žádostí o změnu nastavení tenantu. Proto jsem postavil [Agent Chat Simulator](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure/chat-simulator). Není to klient Microsoftu ani zadní vrátka do firemních Teams. Je to moje webová aplikace, která při testování **hraje roli kanálu Teams**. Pošle na bridge zprávu ve formátu Activity Protocol a přijme odpověď přes Connector API. Simuluji tedy prostředníka, ne inteligenci juniora: jestli má odpovídat Hermes, musím připojit jeho skutečný endpoint.

![Agent Chat Simulator v režimu DEMO: Alice a Bob sdílejí testovací soubor Wordu a kartu s tlačítkem Approve. Jde o simulátor, ne o snímek z Teams.](/images/2026/agent-chat-simulator.png)

**Bez přístupu k nastavení tenantu** bych začal lokálně. V adresáři `chat-simulator` je [návod ke spuštění](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/chat-simulator/README.md#run-and-build); místo výchozího přihlášení přes Entra zvolím výslovně [časově omezený režim DEMO](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/chat-simulator/README.md#explicit-expiring-demo-mode). Nastavím vlastní přístupový kód, konec platnosti nejvýš za 30 dní a potvrzení `test-data-only`. Kód **neověřuje identitu**: kdo ho zná, může si zvolit libovolné jméno. Používám tedy jen smyšlené lidi a soubory. Pro zapojení workera zaregistruji v simulátoru jeho bridge `/api/messages` a na obou stranách nastavím shodný klíč pro tento demo kanál. Samotným spuštěním UI mi model ani agent nevznikne.

První pokus bych udělal ve dvou krocích: napsat agentovi v 1:1 a pak ho zmínit v týmovém vlákně. Objeví se odpověď tam, kam patří? Co se stane, když na jeho kartě kliknu na tlačítko? Takhle můžu ladit i reakce, přílohy a HTML widgety, aniž bych publikoval balíček do Microsoft 365. **Co tím neověřím:** jestli můj tenant povolí produkční identitu a oprávnění, jak se zachová skutečný klient Teams nebo zda půjde zapsat dokument přes Graph či Work IQ. K tomu pořád potřebuji příslušné služby. [Varianta s reálným Hermesem v Azure](https://github.com/tkubica12/agent-demos/blob/main/autopilots-on-azure/docs/simulator-deployment.md) zase potřebuje vlastní cloudové prostředí a model, ale nepotřebuje Agent 365 ani publikování do Teams.

:::
:::

::: closing
Za mě se digitální kolega pozná, až se v projektu zase něco změní: **to, co jsem ho minule naučil, dnes sám použije a ozve se tomu, kdo na změnu potřebuje reagovat**.
:::
