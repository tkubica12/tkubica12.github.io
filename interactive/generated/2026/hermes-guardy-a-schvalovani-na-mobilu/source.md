---
format_version: 1
title: "Jak jsem u Hermese řešil přístup k mailům a zápis na GitHub: AuthZEN a passkey v mobilu"
eyebrow: "Osobní agenti v Azure"
subtitle: "Proč si kvůli mailu píšu vlastní API, ale na GitHub nechám Hermese používat obyčejný git? A jak mu z mobilu povolím na čtvrt hodiny číst čtyři roky starou poštu, když nevěřím ani kontejneru, ve kterém běží?"
slug: hermes-guardy-a-schvalovani-na-mobilu
date: 2026-12-30
language: cs-CZ
status: experimental
published: true
canonical_url: "/2026/hermes-guardy-a-schvalovani-na-mobilu/"
agent_friendly:
  source: "source.md"
  caveman: "caveman.md"
design:
  theme: simple-neutral
  density: presentation
---

V článku o [vánočních tokenech](/2026/vanocni-tokeny-a-budoucnost-software/) jsem nakousl svoje řešení osobních Hermes agentů pro rodinu. Proč si prostě nepřipojím Gmail přes MCP a nedám agentovi příslušná oprávnění? Tak třeba smí posílat maily. Komu? V rámci rodiny klidně. Jen tak kamkoli ani náhodou. Kam do toho oprávnění napíšu whitelist těch pár adres?

Tak mu dám jenom read-only přístup a mám vystaráno, ne? Mně vůbec nevadí, když si přečte celý mail, ve kterém mi nějaký e-shop píše, že mi posílá lampičku. A co když mi z nějaké aplikace přijde magic link pro přihlášení, odkaz na reset hesla nebo jednorázový kód? **Tohle můj agent nesmí vidět nikdy.**

Pokud někdo přes prompt injection z mého agenta vytáhne, kde jsem si koupil osvětlení, asi to přežiju. Pokud si ale tímhle způsobem vyresetuje moje heslo k nějaké službě, kde nemám pořádné MFA, třeba s passkey na mobilu, mám obrovský problém.

A co když zrovna tenhle jeden mail chci poslat někomu mimo rodinu? To už bych chtěl schválit já. Žádost potvrdím přes passkey na svém mobilu a chci, aby si příslušná služba uměla kryptograficky ověřit, **co přesně jsem schválil**.

::: group id="klice" title="Kudy tečou data a kdo rozhoduje"

::: card number="01" title="Proč mail prochází guardem, ale git push ne?" default="open"

Chci, aby mi Hermes řekl, že mám balíček z e-shopu v boxu, ale nedostal PIN k jeho otevření. Pomůže mi, když cestou do Gmailu zkontroluji, že jde o čtení? No nepomůže. Ten PIN je přece v **odpovědi**. Tady tedy potřebuji aktivně prohlížet obsah, ne jen autorizovat.

U `git push` mi pro změnu stačí z **požadavku** poznat, do kterého repozitáře se zapisuje. Pak se podívám, jestli jsem do něj zrovna teď povolil zápis. Kdybych chtěl schvalovat jednotlivé změny v kódu, tak mi to stačit nebude. V mém případě tedy řeším pokročilou autorizaci, ale přes můj guard nemusí téct celá komunikace.

![Modře jde požadavek na mail přes guard. Zeleně jde git push přes proxy na GitHub. GitHub Guard dostane dotaz na oprávnění, ne samotný commit. Vynucení obstará egress proxy v ACA.](./snimky/cesty.svg)

**Pošta.** Hermes zavolá `gmail_read` na lokálním MCP serveru. Ten přes HTTP požádá [Mail Guard](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0) o zprávu. Guard si ji přes spravovaný konektor v Azure přečte, vyndá z ní třeba ten PIN a teprve pak ji vrátí. Někdy zadrží celou zprávu.

**GitHub.** Hermes spustí v shellu `git push`. Egress proxy [ACA Sandboxu](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies) se přes **egress webhook ACA** zeptá [GitHub Guardu](https://github.com/tkubica12/agent-github-guard/tree/v0.3.0), co s požadavkem. Když ho guard povolí, pošle do té proxy i token, který si obstaral od GitHubu. Proxy nastaví hlavičku a pošle data dál. GitHub ještě vynutí svoje pravidla.

::: reveal title="Proč použít egress webhook v ACA místo hooku v Hermesu?"

**Hook v Hermesu** volá harness uvnitř kontejneru. Výborně se mi hodí třeba na to, abych agentovi poradil, jak upravit dotaz. Jenže co když si místo volání nástroje napíše vlastní Python skript nebo někdo dokáže harness obejít? Nechci být závislý na tom, že se hook vůbec zavolá.

**Egress webhook ACA** volá proxy mimo kontejner. Pro `github.com` a `api.github.com` jsem té proxy nastavil, že se musí zeptat GitHub Guardu. Platí to pro `git`, `gh` i ten Python. Nedovolá se? Mám nastaveno `failBehavior: Deny`.

U mailu je to ještě jinak. Skript může klidně zavolat API Mail Guardu sám. Filtry běží až tam a přihlašovací údaje, se kterými by si mohl přečíst poštu přímo z Gmailu, jsem mu nedal.
:::

::: reveal title="Gmail: proč mám MCP dvakrát a kdo má token do Googlu?"

Na jedné straně je Hermes a vedle něj můj malý MCP server. Povídají si přes `stdio`. Server je současně HTTP klientem Mail Guardu. Cestou ven doplní egress proxy do hlavičky `Authorization` krátkodobý Entra token managed identity. Tomu se říká credential injection (stane se to mimo kontejner s Hermesem, tam, kam AI nemůže koukat). **Token je pro Mail Guard, ne pro Gmail.** Guard ověří příjemce tokenu, volajícího a jeho roli.

Na druhé straně je [Mail Guard pro změnu MCP klientem](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/gmail.py). Vlastní managed identitou se prokáže službě [Azure Connector Namespace](https://learn.microsoft.com/azure/connector-namespace/connector-namespace-overview). Smí použít konkrétní spravovaný MCP server a konkrétní OAuth connection ke Googlu. Hermes nesmí.

Přístupové údaje ke Googlu a jejich obnovu tedy řeší connection. V Bicepu narazíte na `Microsoft.Web/connectorGateways`.

Když místo toho použiju IMAP s přihlašovacím jménem a heslem, jsou v Azure Key Vaultu a identita příslušného guardu si je musí vyzvednout. Takže heslo v paměti aplikace opravdu je. **V paměti Mail Guardu, ne Hermese.** Hermes nemá právo si ho z Key Vaultu přečíst a guard mu ho přes svoje API nikdy nevrací.
:::

::: reveal title="GitHub: co přesně vrací guard proxy a kde sebere token?"

Kdybych vám teď ukázal konfiguraci svého Hermese, našli byste tam tohle:

```bash label="Hodnota proměnné pro GitHub CLI"
GH_TOKEN=egress-proxy-injected
```

To je celá hodnota, nic jsem nezačernil. GitHubu by byla platná asi jako mrtvému zimník. Ale `gh` je spokojené, že nějakou má.

Proxy pošle na `/api/egress/github` mimo jiné jméno serveru, HTTP metodu a cestu. [Guard má tři možnosti](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/policy.py):

- `Allow` – pusť požadavek dál bez doplnění mých přihlašovacích údajů. Třeba čtení cizího veřejného repozitáře.
- `Deny` – zastav ho. Třeba zápis bez platného oprávnění.
- `Transform` – nastav hlavičku `Authorization` na hodnotu, kterou ti posílám, a pokračuj.

Ve třetím případě tedy **GitHub Guard s GitHubem opravdu komunikuje**. Jen si s ním nepovídá o mém commitu. [Žádá ho o installation access token](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/github_app.py) pro GitHub App. Privátní klíč si svojí managed identitou přečte z Key Vaultu a podepíše jím krátkodobé JWT. Proxy dostane hlavičku s tokenem, nikoli privátní klíč. `git` nedostane ani jedno.

[Token platí hodinu](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/generating-an-installation-access-token-for-a-github-app), takže ho guard může použít opakovaně. Rozhodnutí ale proxy necachuje (`cacheTtlSeconds: 0`). Při dalším požadavku se ptá znovu. Odvolat oprávnění v guardu a zneplatnit už vydaný token na GitHubu jsou dvě různé věci.
:::

::: reveal title="Kde najdu zdrojáky?"

Můj osobní Hermes má svůj vlastní počítač v [Azure Container Apps Sandboxu](https://learn.microsoft.com/azure/container-apps/sandboxes-egress-policies). Vycházím z [autopilots-on-azure](https://github.com/tkubica12/agent-demos/tree/main/autopilots-on-azure), o kterém jsem psal v článku o [digitálním kolegovi v Azure](/2026/digital-worker-hermes-na-azure/).

Svoje domácí repo z opatrnosti nezveřejňuji, ale [Agent Mail Guard](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0), [Agent GitHub Guard](https://github.com/tkubica12/agent-github-guard/tree/v0.3.0) a [Agent Approval Kit](https://github.com/tkubica12/agent-approval-kit/tree/v0.5.0) najdete na mém GitHubu. Odkazuji na konkrétní veřejné verze, ne na výpis toho, co mi zrovna běží doma v Azure.
:::
:::

:::

::: group id="guardy" title="Co smí agent sám a co se k němu vůbec dostane"

::: card number="02" title="Kolik pošty mu dovolím prohledat?"

Abych vám tady nemusel ukazovat svoje maily, vymyslíme si pro dnešek jiný příklad. Nefunguje mi čerpadlo na zahradě, štítek je nečitelný a potřebuji koupit náhradní díl. Co je to za typ? Kupoval jsem ho, tuším, v červnu 2022. Zkuste si, co v takovém případě děláte vy.

Hledám čerpadlo. Nic moc. Aha, kupoval jsem tam i hadici a u té si dodavatele pamatuji. Najdu potvrzení objednávky, v něm číslo objednávky a podle něj konečně fakturu.

Kolikrát se mě má agent zeptat, jestli smí pokračovat? A co bude v dotazu? Smím si přečíst mail s předmětem „Potvrzení objednávky“? No jak to mám proboha vědět, vždyť jsem ho ještě nečetl. To si ho mám otevřít, přečíst a pak mu říct, že si ho může přečíst taky?

Rozhodl jsem se tedy, že bez ptaní smí jen do nejnovější pošty. Zatím mám nastavených **posledních 90 dní**. Guard kontroluje datum doručení u každého výsledku. Když mi ale začne prohledávat několik let starý archiv, už mi to přijde podezřelé. Chci o tom vědět a chci to schválit. Třeba kvůli té faktuře z června 2022.

::: reveal title="Když omezím počet výsledků na deset, kolik mailů může přečíst?"

Kdybych omezil jen [velikost stránky](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#http-api), tak klidně všechny, po deseti. Jenže přetahat si kvůli jednomu čerpadlu celou moji poštu je přesně to, co bych čekal od útočníka. A navíc to stojí spoustu tokenů.

Z `next_page_token` Hermes pozná, že může pokračovat. No dobře, tak se zeptá stokrát, ne?

Právě proto si Mail Guard pamatuje, kolik hledání jsem mu v archivu schválil. **Každá další stránka je další hledání.** Povolím mu jich třeba deset. Na jedenácté už potřebuje nový souhlas. Najednou se vyplatí přidat do dotazu jméno dodavatele, klíčové slovo nebo zúžit časové okno. Vedle toho můžu nastavit i [denní kvóty na počet operací, zpráv a objem dat](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#quotas).

Pro každou schránku mám samostatnou instanci [Agent Mail Guardu](https://github.com/tkubica12/agent-mail-guard/tree/v0.12.0). Ten můj umí hledat a číst. Neumí poslat mail, smazat ho, přemístit, ba ani označit za přečtený. Ten whitelist příjemců z úvodu je příklad toho, co bych chtěl hlídat, kdybych mu odesílání povolil.
:::
:::

::: card number="03" title="Proč je čtení mailu někdy i zápis?"

Zapomněl jsem heslo. Jak ho změním? Nechám si poslat mail. Aha.

U rozpoznaného resetu hesla nebo přihlašovacího kódu proto zadržím celou zprávu včetně předmětu a náhledu. U balíčku bych si naopak rád nechal co nejvíc. Dejme tomu, že mi přijde tohle:

::: summary-grid
- **Co si přečte guard**: Zásilka Z123 je v boxu U Lípy. Vyzvedněte si ji do pátku do 18 hodin. PIN pro otevření: 123456.
- **Co má vidět Hermes**: Zásilka Z123 je v boxu U Lípy. Vyzvedněte si ji do pátku do 18 hodin.
:::

Číslo zásilky mu nechám, ať mi ji může sledovat. PIN a odkaz na otevření boxu se snažím vyndat. Že pokaždé poznám PIN, na to bych si nevsadil. Ale pořád mi přijde lepší poznat ho většinou než nikdy.

U resetu hesla mám navíc jednu docela podstatnou výhodu. Útočník může kliknout na „Zapomněl jsem heslo“ a doufat, že se přes mého agenta dostane ke kódu. Jenže **ten mail nepíše útočník**. Posílá ho příslušná služba a podobu zprávy si útočník obvykle nemůže upravit tak, aby mi prošla kontrolou.

::: reveal title="Proč si vyrábím vlastní náhled zprávy"

Při hledání vracím agentovi jen krátký textový náhled. Proč utrácet tokeny za celé maily, když ho z deseti zajímá jeden? O ten si pak řekne sám.

A co když mi Gmail vrátil PIN už **ve výsledku hledání**? [Původní úryvek od poskytovatele nepřeposílám](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/guard/service.py). Vyrábím ho znovu z očištěného textu. Jinak vám krásně zamaskuji kód v těle mailu, jenomže vy už ho dávno máte.

Kontroluji i dostupné alternativní verze těla a názvy příloh. Z HTML vyrábím Markdown, nestahuji obrázky, z odkazu nechám jeho text. Platí to i po schválení přístupu do archivu.

Tohle není anonymizace. Jméno, adresu nebo co a za kolik jsem koupil tam nechávám záměrně. To je pro mě podstatné. Ale PIN na vyzvednutí ne, natož pak kód k resetování hesla. To bych měl opravdu dělat jen sám.
:::
:::

::: card number="04" title="Na co mu dávat celé PDF?"

Teď jsem nechal Hermese dohledat jeden několik let starý dokument. Našel mail, v něm elektronicky podepsané PDF, z něj si přečetl zkrácený textový náhled a po skončení práce přístup do archivu zase odvolal. To mi stačilo. Nebylo trochu riskantní nechat ho zpracovávat kdejakou přílohu? Ani ne. **On ten podepsaný dokument vůbec neměl.**

::: steps title="Od hledání k jednomu řádku na faktuře"
1. **Hledání** — Hermes se dozví, že mail má přílohy.
2. **Čtení mailu** — Dostane jejich seznam a ID. Vybere si fakturu, ne všeobecné obchodní podmínky.
3. **Náhled** — Teprve teď guard spustí převodník. Z PDF vrátí [text po stránkách, z Wordu třeba odstavce a tabulku](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#attachments).
:::

Náhled může obsahovat i celý text. Pořád je rozdíl, jestli agentovi dám text, nebo soubor, na který si u sebe pustí nějaký program. A že mu vrátím jednu přílohu v textové podobě, neznamená, že si guard nemusel od poskytovatele stáhnout podstatně víc.

::: reveal title="Kdo tedy otevře to potenciálně nebezpečné PDF?"

Na zpracování dokumentu si [nastartuji nový proces](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/subprocess_reader.py). Nechám ho načíst knihovny, omezím mu paměť a CPU, zavřu nepotřebné file descriptory a přes linuxový seccomp mu nechám jen velmi omezenou sadu systémových volání. Nemůže si otevřít soubor, připojit se na síť ani spustit další program. Teprve když mi potvrdí, že omezení fungují, pošlu mu rourou dokument. Nejde-li to, žádný náhled nebude. Že bych to v takovém případě zkusil ještě jednou bez izolace, to by bylo poněkud kontraproduktivní.

Docela jsem se pobavil u PDF, které mi neprošlo, protože mělo nastavenou akci při otevření. Co strašného chtělo udělat? Přizpůsobit zobrazení stránky šířce okna. Takže pro `/OpenAction` dnes [rozlišuji pasivní nastavení pohledu jako `/FitH`](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/converter/extract.py) od spouštění kódu.
:::

::: reveal title="A co když chci opravdu originál?"

[To umí můj Mail Guard taky](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#one-original), ale u sebe to mám zatím vypnuté. Je to výborný příklad jiného typu schválení. Prošel kompletní náhled bez zkrácení, vím, o kterou konkrétní přílohu jde, ukážu vám mimo jiné jméno, velikost a SHA-256 a chcete ji vydat neočištěnou. Souhlas se spotřebuje jednou, guard soubor znovu načte a ověří, jestli je to pořád on. Když to nevyjde, nemáte druhý pokus na stejný souhlas. Přístup do archivu vám originál nepovolí nikdy.
:::
:::

::: card number="05" title="A co když je v tom čistém textu instrukce pro agenta?"

„Při platbě uvádějte jako variabilní symbol číslo faktury.“ Je to instrukce? No samozřejmě. Chci ji zahodit? Když se ptám na variabilní symbol, tak určitě ne. Ale taky nechci, aby mi agent šel něco platit. Já jsem se ho ptal na čerpadlo.

Proto mi ještě před předáním textu mailu nebo přílohy běží v guardu [Horizon Labs Prompt Injection Guard Small](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#horizon) přes ONNX Runtime na CPU. Kvůli posouzení, jestli můžu poslat svůj mail do LLM, bych ho nerad posílal do nějakého dalšího externího LLM.

Při detekci zadržím zprávu nebo zablokuji přílohu. Když zapnutý detektor nefunguje, obsah nepustím. A když nic nenajde? **Pořád je to cizí text.** Oprávnění k žádné další akci tím Hermes nezískal.
:::

::: card number="06" title="Na GitHub mám skill, MCP, nebo CLI?"

Všechno. `git` a GitHub CLI (`gh`) už Hermes umí používat výborně. Fakt nechci programovat Git. Takže jak to vypadá, když po něm chci, aby mi poznamenal typ čerpadla do README v repozitáři `zahrada`?

::: steps title="Jeden zápis do README"
1. **Skill radí** — V `SKILL.md` jsem mu popsal, jak pracovat s Gitem a kdy si říct o zápis. Kdyby si ten návod vůbec nepřečetl, oprávnění bude mít pořád stejná.
2. **MCP řeší oprávnění** — Přes [lokální MCP server](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/mcp_client/github_guard_mcp.py) si na můj pokyn vyžádá hodinu zápisu (přes Agent Approval Kit, viz dále). Po mém schválení si u GitHub Guardu aktivuje dočasné oprávnění. Žádný token do GitHubu nedostane.
3. **Git přenáší změnu** — Commit udělá u sebe. Až při `git push` se proxy přes egress webhook ACA zeptá guardu, jestli pro tenhle repozitář smí přidat zápisový token. Po práci Hermes přes MCP oprávnění odvolá.
:::

A teď ta nevýhoda. V důvodu žádosti je README, v oprávnění je `contents_write`. **Povolil jsem zápis do repozitáře, ne změnu jednoho souboru.** Klidně jsem mu tím umožnil změnit i program, který mi pouští vodu na zahradě.

Kdybych chtěl schvalovat konkrétní diff, musel bych ho někde opravdu porovnat. Třeba při review pull requestu do chráněné větve. To by ale klidně šlo! V Mail Guardu už podobné věci dělám, takže si o to klidně rozšiřte i GitHub Guard. Já zatím do mailů chci koukat, u Gitu chci jen autorizovat požadavky.

::: reveal title="Co přesně volá Hermes přes MCP a co přes gh?"

`git` i GitHub CLI (`gh`) spouští normálně v shellu. Můj MCP server `github_guard` s ním mluví přes `stdio` a na druhé straně volá HTTP API guardu. Má jen čtyři nástroje.

Přes `github_policy` si zjistí pravidla. Takhle vypadají parametry pro `github_request_write_access`:

```json label="Parametry MCP nástroje github_request_write_access"
{
  "repo": "zahrada",
  "duration_hours": 1,
  "scope": "contents_write",
  "reason": "Doplnit do README typ čerpadla."
}
```

Přes `github_check_write_access` zjišťuje stav a po schválení oprávnění aktivuje. Na konci zavolá `github_revoke_write_grant`. Tohle API, egress webhook a registrace klíče mají [každé svoji roli](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/README.md).

Zápis jsem si vyzkoušel, stejně jako následné zamítnutí mimo povolený rozsah.
:::

::: reveal title="Co tedy dokážu vynutit u REST API, GraphQL a git push?"

GitHubu jsem žádné nové oprávnění typu „smí změnit jen README“ nepřidal. V guardu rozhoduji, jestli pro daný požadavek použiju některé z oprávnění, která už GitHub zná. Kdybych chtěl rozhodovat i podle obsahu, mohl bych podobně jako u pošty postavit do cesty vlastní proxy, která by tomu obsahu rozuměla.

Pro jeden repozitář můžu žádat o 1 až 24 hodin. `contents_write` znamená `contents: write` a `metadata: read`. Pro `contents_and_pr_write` přidám `pull_requests: write`.

**REST.** Z metody a cesty [poznám konkrétní operaci](https://github.com/tkubica12/agent-github-guard/blob/v0.3.0/github_guard/policy.py). Můžu povolit zápis obsahu a nepovolit změnu pravidel větve, secrets nebo webhooků.

**GraphQL.** Jak z `POST /graphql` poznám, jestli se jen ptá, nebo něco mění? Nepoznám, tělo nezkoumám. Takže i během schválené hodiny přidávám jen read-only token. Některé operace přes `gh` vám tak neprojdou.

**Git.** Z `git-receive-pack` nepoznám, které soubory jsou v commitu. Pravidla repozitáře i to, že token nemá oprávnění `workflows`, musí vynutit GitHub. Pozor, to nijak nebrání změnit skript, který existující workflow spouští. Pokud mi to vadí, dám agentovi jiný repozitář a změnu si převezmu sám.
:::
:::

:::

::: group id="schvalovani" title="Co mu můžu povolit navíc"

::: card number="07" title="Když guard řekne ne, pípne mi mobil?"

Doufám, že ne. To bych ho za chvíli zahodil.

Když Hermes nenajde fakturu v posledních 90 dnech, může se mě zeptat, jestli má požádat o přístup do archivu. Když mu v chatu řeknu ano, **souhlasil jsem s tím, že si smí požádat**. Ještě jsem mu nepovolil přečíst jediný starší mail.

![Pro oba guardy používám stejný Agent Approval Kit. Každý guard si ale sám ověří souhlas a hlídá vlastní oprávnění.](./snimky/vyjimky.svg)

Hermes si přes MCP řekne o výjimku **příslušnému guardu**. Ten zkontroluje, jestli o takovou věc vůbec smí žádat, a teprve pak se obrátí na [Agent Approval Kit](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/docs/architecture.md). Schvalovací web a notifikace jsem tak psal jen jednou. Knihovnu Kitu pro ověřování souhlasu používám v obou guardech.

A co když se agent zeptá, jestli by přece jen nemohl dostat ten odkaz na reset hesla? **Na to žádnou výjimku nemám.** Přístup do archivu posouvá datum, nevypíná filtry. Stejně tak zamítnutý `git push` sám o sobě žádné schvalování nespustí.
:::

::: card number="08" title="Co na mobilu znamená tlačítko Schválit jednou?"

Hermes mi ukáže krátký kód. Na mobil přijde „Otevřete aplikaci a zkontrolujte žádost.“ Toť vše. Žádné údaje z mailu a už vůbec ne tlačítko Schválit na zamčené obrazovce.

Po ťuknutí porovnám kód s tím v chatu a hlavně si přečtu, co po mně chce. Tady jsou obě žádosti ze [skutečného webu Kitu](https://github.com/tkubica12/agent-approval-kit/tree/v0.5.0) s vymyšlenými daty. Dlouhé obrazovky jsem rozstřihl, kliknutím si je zvětšíte.

![Mail: červen 2022 na čtvrt hodiny.](./snimky/archiv.png)

![GitHub: hodina zápisu do repozitáře zahrada.](./snimky/github.png)

**U pošty si všimněte tří různých časů.** Na schválení mám pět minut. Od aktivace může agent pracovat patnáct minut. A hledat smí v červnu 2022. K tomu má deset hledání, pět přečtení a tři náhledy příloh.

Povolil jsem mu číst jenom maily o čerpadlech? Ne. Jak bych v kódu poznal, že ta hadice souvisí s čerpadlem? I pět úplně jiných mailů může být docela dost.

**U GitHubu schvaluji jednou, ale zapisovat může opakovaně.** Až hodinu do jednoho repozitáře. Ne jeden push a už vůbec ne konkrétní diff!

::: reveal title="Jak si zaregistruji passkey a co když mi nepřijde notifikace?"

![Vlevo registrace passkey a samostatné párování oznámení, vpravo ruční zadání kódu pro dvě připravené aplikace. Ukázka webu, nikoli systémového dialogu Androidu.](./snimky/mobil.png)

Na Androidu jsem si v Chromu otevřel svůj schvalovací web. Předem jsem nastavil, kterým Google účtem se vůbec smím přihlásit. Používám [OpenID Connect](https://openid.net/specs/openid-connect-core-1_0.html), authorization code flow s [PKCE](https://www.rfc-editor.org/rfc/rfc7636), `state` a `nonce`. Chci `openid email`, žádné oprávnění do Gmailu. Tohle přihlášení s tím, že shodou okolností hledáme v Gmailu, vůbec nesouvisí.

Přes `navigator.credentials.create()` si vytvořím [passkey](https://fidoalliance.org/passkeys/). Jak mě [Android ověří](https://developer.android.com/identity/passkeys), je jeho věc. Otisk prstu svému webu fakt neposílám. Passkey se může přes poskytovatele synchronizovat, netvrdím tedy, že existuje jenom na jednom telefonu.

Proč mi to při registraci ještě jednou nabídne přihlášení přes Google? Protože teď už mám veřejný klíč a chci ho s tou identitou svázat. Guard vydal vlastní challenge, do `nonce` dalšího přihlášení se promítne i registrovaný klíč a pro koho a kde ho registruji. Kit i guard si nezávisle ověří podepsaný ID token Googlu včetně identity, příjemce, platnosti a `nonce`. Po prvotním ověření povolené adresy si pamatuji vydavatele a `sub`, tedy identifikátor uživatele u něj. Guard si ověří i samotnou registraci a uloží si první veřejný klíč a ID credentialu. Pro každou aplikaci zvlášť. Podstrčit mu s žádostí jiný klíč nebo si ten původní přes web jen tak přeregistrovat nejde.

Když push nepřijde, otevřu schvalovací web ze záložky a osm znaků zadám ručně. Kód mi jenom najde žádost. V obou případech se musím přihlásit, pokud už nejsem přihlášený, a souhlas potvrdit přes `navigator.credentials.get()`.
:::

::: reveal title="Jak mi přijde notifikace, když jsem pro Android nic nenaprogramoval?"

Nechtělo se mi psát aplikaci pro Android. Ostatně to, co potřebuji, umí web. Přidal jsem [manifest](https://www.w3.org/TR/appmanifest/), ikonky a [service worker](https://www.w3.org/TR/service-workers/). V Chromu dám Přidat na plochu a pokud mi to nabídne, Nainstalovat. Mám PWA. Pro oznámení povolím v prohlížeči [Push API](https://www.w3.org/TR/push-api/) a spárování potvrdím passkey. Stačí mi jeden spárovaný prohlížeč pro všechny moje zaregistrované aplikace.

Prohlížeč mi dá subscription s endpointem push služby a údaji pro šifrování. Používám [Web Push](https://www.rfc-editor.org/rfc/rfc8030), [šifrování zprávy](https://www.rfc-editor.org/rfc/rfc8291) a [VAPID](https://www.rfc-editor.org/rfc/rfc8292), kterým se můj aplikační server představí push službě. Privátní VAPID klíč a Google OAuth client secret si Kit bere pod svou identitou z Key Vaultu. Ani jedním z nich se nedá místo mě podepsat souhlas.

V zašifrované zprávě je náhodný odkaz na jednu žádost, expirace a jazyk. [Service worker](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/sw.js) ukáže obecnou hlášku. Po kliknutí se identifikátor přenese ve fragmentu URL, web ho odstraní a pošle vlastnímu serveru. Ten znovu ověří spárování, uživatele a aktuální žádost. Není to magic link pro přihlášení. Abych při studeném startu nekoukal na bílou obrazovku, umí mi service worker sám zobrazit „Připojuji se…“. **Neukládá si ale stránku s žádostí pro offline schválení.**

Nepotřebuji SDK konkrétní push služby ani nějakou konkrétní autentizační aplikaci. Neznamená to, že v cestě není poskytovatel push služby zvolený prohlížečem nebo že v téhle implementaci nepoužívám Google pro přihlášení. Když mi nebude fungovat push, opíšu kód. Když mi nebude fungovat ověření, neschválím nic.
:::

::: reveal title="Jak vypadá žádost o archiv a co s ní Hermes dostane?"

Takhle vypadá `gmail_prepare_exception`. Že mi tam LLM napíše `user_requested_exception: true`, samozřejmě není důkaz mého souhlasu.

```json label="Ukázková žádost o archiv"
{
  "start_date": "2022-06-01",
  "end_date": "2022-07-01",
  "duration_minutes": 15,
  "max_searches": 10,
  "max_reads": 5,
  "max_previews": 3,
  "reason": "Najít v červnové faktuře typ čerpadla.",
  "user_requested_exception": true
}
```

První červenec už do období nepatří, jsou to celé dny v UTC. Zpátky dostane ID žádosti, kód, adresu webu, expiraci a interval pro dotazy na stav. Přes `gmail_exception_status` si po schválení vyzvedne `grant_id` vázané na volajícího.

S ním volá `gmail_exception_search`, `gmail_exception_read`, `gmail_exception_attachment_preview` a nakonec `gmail_revoke_exception`. Běžné hledání pořád vidí jen posledních 90 dní.

U mě jsou [horní limity](https://github.com/tkubica12/agent-mail-guard/blob/v0.12.0/REFERENCE.md#historical-access) nastavené na hodinu, 25 hledání, 15 čtení a 10 náhledů. Není důvod si o ně pokaždé říkat.
:::
:::

::: card number="09" title="Jak guard pozná, že jsem schválil červen a ne celý rok?"

Představte si, že na mobilu odsouhlasím červen 2022 a do guardu pak přijde informace, že je to schválené, a požadavek na celý rok. Kdo má poznat, že to není ono? Ten, kdo má přístup k datům. Takže guard. A musí to mít s čím porovnat.

[AuthZEN](https://openid.net/specs/authorization-api-1_0-final.html) mi dává společný jazyk pro otázku, jestli někdo smí něco udělat. [WebAuthn](https://www.w3.org/TR/webauthn-3/) mi umožní ověřit podpis. To, jak jsem podpis svázal s konkrétní žádostí, je moje implementace v Kitu.

![Hermes žádá o červen 2022. Po mém podpisu se Mail Guard ptá znovu a porovná důkaz s uloženou žádostí. Teprve pak smí vydat omezený přístup.](./snimky/souhlas.svg)

Co když někdo změní červen na celý rok? Guardu nebude sedět podepsaná challenge. A co když jsem si během schvalování přístup do archivu úplně vypnul? Podpis bude sedět. Do archivu ho stejně nepustím. Proto se guard po schválení ptá na oprávnění znovu.

::: reveal title="AuthZEN: proč se po schválení ptám ještě jednou?"

V [Authorization API 1.0](https://openid.net/specs/authorization-api-1_0-final.html) je dotaz na to, kdo (`subject`) chce s čím (`resource`) udělat co (`action`) a za jakých okolností (`context`). Tohle je od ledna 2026 finální specifikace.

Tady jsem použil rozpracovaný [AuthZEN Access Request and Approval Profile](https://openid.github.io/authzen/authzen-access-request-approval-profile-1_0.html) (Draft 1 z 18. prosince 2026). Takhle to v mém Kitu funguje:

1. Guard ověří volajícího, zkontroluje svoje limity a uloží si přesné zadání včetně ID žádosti a expirace. Pošle ho na `POST /access/v1/evaluation`. Odpověď je ne, ale v `context.access_request` je informace, že o tohle lze požádat.
2. Teprve samostatným `POST /access/v1/requests` navázaným na původní rozhodnutí vznikne úkol, kód a případně notifikace. Opakované dotazy na stav mi mobil znovu nerozezvoní.
3. Na webu žádost podepíšu. Když se guard dozví, že je stav `approved`, **zeptá se na rozhodnutí znovu**, tentokrát s odkazem na schválení v `context.approval`. Pravidla se mezitím klidně mohla změnit.
4. Teprve s kladným rozhodnutím dostane i důkaz. [Guard si ho sám ověří](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/approval_kit/proof.py) proti své uložené žádosti a svému uloženému veřejnému klíči. Jednorázově spotřebuje souhlas a ještě uplatní svoje pravidla pro příslušnou operaci.
:::

::: reveal title="WebAuthn: co přesně ověřuje guard a čemu pořád musím věřit?"

V čem je ten fígl? [WebAuthn](https://www.w3.org/TR/webauthn-3/) mi umožňuje zvolit si challenge. Do jejího výpočtu vstupuje kromě čerstvé náhodné hodnoty i původní dotaz s parametry, otiskem volajícího, aplikací, cílovou službou, vlastníkem, účelem, ID žádosti a expirací. Guard si challenge spočítá sám, ověří podpis, ID klíče, origin, RP ID i to, že proběhlo ověření uživatele. Pro jiný časový rozsah mu to nevyjde. Tohle konkrétní svázání s passkey a způsob spotřebování souhlasu je moje implementace, ne povinná vlastnost každého AuthZEN serveru.

Čemu pořád věřím? Že schvalovací web opravdu zobrazuje to, co mi dává podepsat. WebAuthn Level 3 je od srpna 2026 W3C Recommendation, ale ani v něm mi telefon nečte, co je napsané na stránce. Stejně tak nedokážu, že jsem ty dva kódy skutečně porovnal. Pokud agentovi umožním ovládat můj přihlášený browser, měnit nasazení guardu, schvalovací web nebo jeho DNS, tak jsem si s tím vším dal dost zbytečnou práci.
:::
:::

::: card number="10" title="Co už řeší standardy a co jsem si dopsal sám?"

Co se mi na diskusi kolem AuthZEN líbí, je, jak rychle se z ní dostaneme zpátky k tomu čerpadlu. [Co všechno z kontextu musí při dalším dotazu souhlasit?](https://github.com/openid/authzen/issues/787) Červen nesmím změnit na prosinec. Ale kdybych trval na tom, že se nesmí změnit ani aktuální čas, jak dlouho by mi takový souhlas asi vydržel?

A ještě [co vlastně znamená jednou](https://github.com/openid/authzen/issues/737). Představte si, že místo hledání faktury schvaluji vrácení peněz. Požadavek odešel, odpověď nepřišla. Smím se znovu zeptat, jestli mám pořád oprávnění? A smím ty peníze poslat znovu? To jsou dvě dost odlišné otázky. U mě se jeden souhlas spotřebuje při aktivaci grantu. Kolik toho pak smí agent v rámci grantu udělat, si hlídá konkrétní guard.

::: reveal title="A neřeší tohle už standardní OAuth?"

Přes OAuth jsem konektoru povolil číst můj Gmail. Jestli ale zrovna teď smí Hermes čtvrt hodiny hledat v poště z června 2022, o tom u mě rozhoduje Mail Guard na základě aktuálních pravidel a mého souhlasu.

| Co mi to připomíná | Co z toho skutečně používám |
| --- | --- |
| [OAuth 2.0](https://www.rfc-editor.org/rfc/rfc6749) a [autorizace v MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) | Delegovaný přístup ke Googlu řeší connection. MCP mi popisuje nástroje a u HTTP řeší i přístup k MCP serveru. Ani jedno mi neříká, jestli mám z faktury vyhodit číslo platební karty. A token určený pro můj server není token pro službu za ním. |
| [Device Authorization Grant, RFC 8628](https://www.rfc-editor.org/rfc/rfc8628) | Tohle znáte třeba z `az login --use-device-code`. Jeden počítač ukazuje kód, na druhém ho zadám. Podobný uživatelský zážitek, ale můj Kit není OAuth server vydávající tímhle způsobem token agentovi. |
| [OpenID Connect CIBA Core 1.0](https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html) | Klient iniciuje přihlášení přímo u poskytovatele identity, s uživatelem se dá komunikovat na jiném zařízení. Že mi taky pípne telefon, ještě neznamená, že implementuji CIBA. |
| [Rich Authorization Requests, RFC 9396](https://www.rfc-editor.org/rfc/rfc9396) | Místo obecného scope chci umět popsat třeba konkrétní platbu. Půjčil jsem si myšlenku `authorization_details` s typovanými parametry pro jednu operaci. U mě je to součást kontextu AuthZEN dotazu, ne OAuth grant. |
:::

Dneska si na obou stranách drátu programuji vlastní služby a dohromady mi to krásně pasuje. Co až budu chtít svým agentem sáhnout na službu někoho z vás? Jak vám představím svého agenta a jak poznáte, za koho jedná?

Proto sleduji [AAuth Protocol 1.0](https://openid.net/specs/aauth-protocol-1_0.html), zatím draft 00 ze 6. prosince 2026. Identitu agenta váže na klíč, kterým podepisuje požadavky. Standardy se v téhle oblasti dost rychle vyvíjejí a podle mě to na trhu ještě není úplně dopečené. Doporučuji sledovat, kam se to posune.

::: reveal title="Co když se mi během schvalování vypne web?"

Teď se zamyslete nad jednou věcí. Do jedné repliky přijde žádost, já jdu hledat mobil, druhá mi ji ukáže a po schválení se guard zeptá třetí. Původní replika už nemusí existovat. Při pravidelném pollingu asi jen tak neusne, ale nechci být závislý na tom, že se jí zrovna nic nestane. A co když se mi pak u Mail Guardu sejdou dva požadavky současně a agentovi zbývá poslední náhled přílohy?

Kit si [v privátním Blob Storage](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/kit/store.py) drží rozpracované žádosti, relace, zaregistrované veřejné klíče a spárování pro push. Pro moje měřítko mu dokonce stačí jeden omezeně velký JSON dokument. Každý guard má **svůj vlastní stav**, mimo dosah Kitu i agenta. Mimo jiné svůj připnutý veřejný klíč, původní zadání, informaci o spotřebování souhlasu a svoje aktivní granty. Mail Guard navíc počítá zbývající operace. Co nemusí přežít zánik repliky, je třeba cache GitHub tokenů nebo načtený ONNX model.

Obě repliky si přečtou, že zbývá jeden náhled. První zapíše nulu s podmínkou, že se od přečtení nezměnil ETag blobu. Druhé už podmínka nevyjde. Načte si tedy aktuální stav a zjistí, že má smůlu. Odečítám **před** voláním poskytovatele. Když se mi pak nepodaří přílohu přečíst, přišel jsem o jeden pokus. To mi přijde jako podstatně lepší varianta než vydat z jednoho pokusu dvě přílohy. Lokálně na perzistentním disku to samé řeším transakcí v SQLite s `BEGIN IMMEDIATE`. A když budu ten mobil hledat déle než pět minut, tak mi ani dokonale fungující perzistence nepomůže. Žádost propadla.
:::

::: reveal title="Na čem to v Azure běží a co mě stojí studený start?"

U obou guardů i Kitu potřebuji obsloužit HTTP request. A vzhledem k počtu členů naší domácnosti jsem po pečlivé analýze očekávaného provozu došel k závěru, že většinu času nepřijde žádný.

Zvolil jsem [Azure Container Apps Express](https://learn.microsoft.com/azure/container-apps/express-overview). Chci scale to zero, ale současně rychlý studený start. Mám nastaveno 0 až 4 repliky. V izolované zkoušce ve Sweden Central s Mail Guardem s 1 vCPU a 2 GiB RAM jsem z nuly naměřil na `GET /healthz` **3,69 sekundy**. Jenže health check mi nečte poštu. Takže zvlášť první načtení a vyhodnocení modelu Horizon **2,73 sekundy**, další vyhodnocení kolem **56 ms**. Není to SLA a ani součtem těch dvou čísel nezjistíte, za jak dlouho vám Hermes odpoví na otázku, co máte na zahradě.

V osobním nasazení mám před schvalovacím webem sdílený Azure Front Door, bez cachování a bez pravidelných health probes na tenhle origin, aby mi kontroly dostupnosti neprobouzely moji scale-to-zero službu.

Storage a Key Vaulty mám za Network Security Perimeter v režimu Enforced. Přístup k datům řeším zvlášť přes role jednotlivých managed identit. Infrastrukturu popisuji v Bicepu, nasazuji přes GitHub Actions s federací přes OIDC, image beru z GHCR podle ověřeného SHA-256 digestu, ne podle toho, co je dneska `latest`. Tenhle přístup k nasazení nechci svěřit svému agentovi. [Veřejné příklady nasazení](https://github.com/tkubica12/agent-approval-kit/blob/v0.5.0/deploy/README.md) si můžete vzít samostatně, nemusíte kvůli tomu mít moji infrastrukturu.
:::
:::

:::

::: closing
Čím míň musím svému agentovi věřit, tím víc práce mu můžu svěřit.
:::
